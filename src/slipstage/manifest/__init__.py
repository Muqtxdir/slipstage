# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The manifest: one slipstage.yaml, one system on one base, one artifact. Its pieces are one module each.
"""

import re
from functools import cached_property
from typing import Annotated, Final, Self

from license_expression import ExpressionError, get_spdx_licensing
from pydantic import AfterValidator, Field, ValidationError, model_validator
from pydantic_core import PydanticCustomError
from ruamel.yaml import YAML
from ruamel.yaml.error import MarkedYAMLError, YAMLError
from slugify import slugify

from slipstage.enums import Arch, PluginName
from slipstage.errors import InvalidManifestError, Problem
from slipstage.manifest.base import Model
from slipstage.manifest.build import Build
from slipstage.manifest.links import Links
from slipstage.manifest.source import Source
from slipstage.manifest.steps import AnyStep, AptStep, DnfStep, FlatpakStep, SnapStep, Step


def _spdx(expression: str) -> str:
    """
    An SPDX license expression, normalised: `gpl-3.0-or-later` becomes `GPL-3.0-or-later`.
    """
    try:
        parsed = get_spdx_licensing().parse(expression, validate=True, strict=True)
    except ExpressionError as exc:
        raise PydanticCustomError("spdx", "not an SPDX license expression: {reason}", {"reason": str(exc)}) from exc  # noqa: EM101
    if parsed is None:
        raise PydanticCustomError("spdx", "not an SPDX license expression: it's empty")  # noqa: EM101
    return str(parsed.render())


class Manifest(Model):
    """
    One slipstage.yaml: what the system is, the base it's built on and the steps installed on it.
    """

    # at least one letter or digit, so it always has a slug
    name: str = Field(max_length=100, pattern=r"[A-Za-z0-9]")
    version: str | None = Field(default=None, max_length=64, description="becomes org.opencontainers.image.version")
    summary: str | None = Field(default=None, max_length=79, description="one line")
    description: str = Field(description="becomes org.opencontainers.image.description")
    # a validator has no place in Field: Annotated carries it
    license: Annotated[str, AfterValidator(_spdx)] | None = Field(
        default=None, description="becomes org.opencontainers.image.licenses"
    )
    links: Links = Field(default_factory=Links)
    from_: Source = Field(alias="from")
    arch: Arch = Arch.AMD64
    build: Build = Field(default_factory=dict, description="named steps; none means just the base")

    @model_validator(mode="after")
    def _found(self) -> Self:
        """
        Only bases slipstage/images has an image for: `from` checks the release, this the arch.
        """
        platforms = self.from_.base.platforms
        if self.arch not in platforms:
            raise PydanticCustomError(
                "Not-Found",  # noqa: EM101
                "{distro} for {arch} not found; {distro} has {arches}",
                {"distro": str(self.from_.distro), "arch": str(self.arch), "arches": ", ".join(sorted(platforms))},
            )
        return self

    @cached_property
    def slug(self) -> str:
        """
        The name in lowercase ASCII letters, digits and -, for file and image names.
        """
        return slugify(self.name)

    def steps_of(self, plugin: PluginName) -> dict[str, Step]:
        """
        The steps `plugin` installs, in document order.
        """
        return {name: step for name, step in self.build.items() if step.plugin is plugin}

    @classmethod
    def from_yaml(cls, text: str) -> Self:
        """
        Parse and validate a manifest; raises InvalidManifestError with every problem.
        """
        try:
            # pure: the C loader reads YAML 1.1, where `yes` and `on` are booleans. duplicate keys are rejected.
            document = YAML(typ="safe", pure=True).load(text)
        except YAMLError as exc:
            raise InvalidManifestError([_yaml_problem(exc)]) from exc
        try:
            return cls.model_validate(document)
        except ValidationError as exc:
            raise InvalidManifestError(_problems(exc)) from exc


def _yaml_problem(exc: YAMLError) -> Problem:
    """
    A YAML syntax error, at its line and column when ruamel knows them.
    """
    if isinstance(exc, MarkedYAMLError) and exc.problem and exc.problem_mark:
        mark = exc.problem_mark
        return Problem(loc=(), message=f"line {mark.line + 1}, column {mark.column + 1}: {exc.problem}")
    return Problem(loc=(), message=str(exc))


_PLUGINS: Final = ", ".join(PluginName)
# pydantic's labels in a location: `[key]`, and the union member tried, like `function-wrap[wrap_val()]`
_LABEL: Final = re.compile(r"[\w-]*\[.*\]")


def _problems(exc: ValidationError) -> list[Problem]:
    """
    Pydantic's errors at YAML paths, in pydantic's words but for an unknown plugin: it lists the tags as enum reprs.
    """
    return [
        Problem(
            loc=_yaml_loc(error["loc"]),
            message=f"plugin {error['ctx']['tag']!r} is not one of {_PLUGINS}"
            if error["type"] == "union_tag_invalid"
            else error["msg"],
        )
        for error in exc.errors()
    ]


def _yaml_loc(loc: tuple[str | int, ...]) -> tuple[str | int, ...]:
    """
    A pydantic location as a YAML path: without pydantic's labels or the plugin a step was validated as.
    """
    out = [step for step in loc if not (isinstance(step, str) and _LABEL.fullmatch(step))]
    if out[:1] == ["build"] and len(out) > 2 and isinstance(out[2], str) and out[2] in PluginName:  # noqa: PLR2004
        del out[2]
    return tuple(out)


__all__ = [
    "AnyStep",
    "AptStep",
    "Build",
    "DnfStep",
    "FlatpakStep",
    "Links",
    "Manifest",
    "SnapStep",
    "Source",
    "Step",
]
