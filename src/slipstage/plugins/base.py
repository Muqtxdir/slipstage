# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The plugin contract, and what plugins return: a Containerfile's stages and instructions as data.

Plugins say what runs; `core/render.py` writes it, so only it knows Containerfile syntax.
"""

from abc import ABC, abstractmethod
from collections.abc import Iterator, Mapping
from typing import ClassVar, Final

from pydantic import BaseModel, ConfigDict, Field

from slipstage.enums import PluginName
from slipstage.errors import Problem
from slipstage.manifest import Manifest, Step

# the stages every Containerfile has: the base image, and the system built on it
BASE: Final = "base"
SYSTEM: Final = "system"


class _Data(BaseModel):
    """
    Built by code, never read from a file: frozen, and every field its own.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")


class Mount(_Data):
    """
    A cache mount when `cache` names one, kept between builds; otherwise an empty tmpfs. Neither reaches the image.
    """

    target: str
    cache: str | None = Field(default=None, description="the cache's id, shared by every build that names it")
    size: str | None = Field(default=None, description="a tmpfs's size, when it needs more than the default")


class Run(_Data):
    """
    A RUN: a command with its environment and mounts, under a comment saying what it's for.
    """

    what: str = Field(description="what it's for: build.<step>, as slipstage.yaml names it, or a plugin's own")
    argv: list[str] = Field(min_length=1)
    env: dict[str, str] = Field(default_factory=dict, description="variables for its command, set with env(1)")
    mounts: list[Mount] = Field(default_factory=list)


class Copy(_Data):
    """
    A COPY from another stage.
    """

    stage: str
    source: str
    target: str


type Instruction = Run | Copy


class Stage(_Data):
    """
    A stage: `FROM from_ AS name`, under a comment saying what it makes, then its instructions.
    """

    name: str
    from_: str = Field(description="a stage before it, or an image")
    about: str
    instructions: list[Instruction] = Field(default_factory=list)


def step_loc(name: str) -> tuple[str, str]:
    """
    Where a step is in the manifest: `build.<name>`.
    """
    return ("build", name)


class Plugin(ABC):
    """
    A plugin: which steps are its own and where they can go.
    """

    name: ClassVar[PluginName]

    def check(self, manifest: Manifest) -> list[Problem]:
        """
        Every problem with this plugin's steps in `manifest`: no package twice, then its own rules.
        """
        steps = manifest.steps_of(self.name)
        if not steps:
            return []
        return [*_listed_twice(steps), *self.rules(manifest, steps)]

    def new(self, manifest: Manifest, steps: Mapping[str, Step]) -> Stage | None:
        """
        Its own stage, built beside the system: none unless it has one.
        """
        return None

    def init(self, manifest: Manifest, steps: Mapping[str, Step]) -> list[Instruction]:
        """
        What it installs into the system: nothing unless it installs there.
        """
        return []

    def end(self, manifest: Manifest, steps: Mapping[str, Step]) -> list[Instruction]:
        """
        What the system takes from its stage, after every plugin's `init`: nothing unless it has a stage.
        """
        return []

    @abstractmethod
    def rules(self, manifest: Manifest, steps: Mapping[str, Step]) -> Iterator[Problem]:
        """
        The plugin's own rules about its steps (at least one) in `manifest`.
        """


def _listed_twice(steps: Mapping[str, Step]) -> Iterator[Problem]:
    """
    A package listed in two of one plugin's steps, ignoring channels and branches.
    """
    listed_by: dict[str, str] = {}
    for name, step in steps.items():
        for package in step.packages:
            # without its //channel or //branch: firefox and firefox//edge are one package
            key = package.partition("//")[0]
            if (other := listed_by.setdefault(key, name)) != name:
                yield Problem(loc=step_loc(name), message=f"{key} is in build.{other} too")
