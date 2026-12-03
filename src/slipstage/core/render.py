# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The render stage: the Containerfile for a manifest, from the jinja2 templates in `resources/templates/containerfile/`.

The templates say what goes where; the helpers here say how an instruction is written, so every RUN is exec form
and nothing a manifest says reaches a shell string.
"""

import json
from collections.abc import Sequence
from typing import Final

from jinja2 import Environment, PackageLoader, StrictUndefined

from slipstage.enums import Engine
from slipstage.manifest import Manifest

_TEMPLATES: Final = Environment(
    loader=PackageLoader("slipstage", "resources/templates"),
    undefined=StrictUndefined,
    # a Containerfile, not HTML: nothing to escape
    autoescape=False,
    trim_blocks=True,
    lstrip_blocks=True,
    keep_trailing_newline=True,
)


def run(argv: Sequence[str], what: str, env: Sequence[str] = (), mounts: Sequence[str] = ()) -> str:
    """
    A RUN in exec form under a comment saying what it's for: its mounts, then argv, through env(1) for `env`.
    """
    if env:
        argv = ["env", *env, *argv]
    # one mount per line, continued with a backslash, then the command
    flags = "".join(f"{mount} \\\n    " for mount in mounts)
    return f"# {what}\nRUN {flags}{json.dumps(list(argv), ensure_ascii=False)}"


def cache(target: str, name: str) -> str:
    """
    A cache mount: kept between builds, shared by every build that names it, never part of the image.
    """
    return f"--mount=type=cache,id={name},target={target},sharing=locked"


def render(manifest: Manifest, engine: Engine) -> str:
    """
    The Containerfile that builds `manifest`'s system on `engine`.
    """

    def tmpfs(target: str, size: str | None = None) -> str:
        """
        An empty tmpfs mount, never part of the image; `size` when it needs more than the engine's default.
        """
        mount = f"--mount=type=tmpfs,target={target}"
        return f"{mount},{engine.tmpfs_size}={size}" if size else mount

    template = _TEMPLATES.get_template("containerfile/Containerfile.j2")
    return template.render(manifest=manifest, run=run, cache=cache, tmpfs=tmpfs)
