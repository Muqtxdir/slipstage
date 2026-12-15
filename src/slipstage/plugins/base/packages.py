# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The base of the package manager plugins: apt, dnf and pacman.
"""

from abc import abstractmethod
from collections.abc import Iterator, Mapping, Sequence
from typing import ClassVar, override

from slipstage.enums import PackageManager
from slipstage.errors import Problem
from slipstage.manifest import Manifest, Step
from slipstage.plugins.base import SYSTEM, Instruction, Plugin, Run, step_loc


class PackagePlugin(Plugin):
    """
    Installs packages into the system with the base's package manager, one RUN per step in file order.
    """

    manager: ClassVar[PackageManager]

    @abstractmethod
    def install(
        self, manifest: Manifest, packages: Sequence[str], what: str, stage: str, env: Mapping[str, str] | None = None
    ) -> Run:
        """
        Return a RUN that installs `packages` in `stage`. `env` is applied last, to override defaults.
        """

    @staticmethod
    def key(manifest: Manifest) -> str:
        """
        Return the end of a cache id, since packages differ per base and arch.
        """
        return f"{manifest.from_.distro}-{manifest.from_.release}-{manifest.arch}"

    @override
    def rules(self, manifest: Manifest, steps: Mapping[str, Step]) -> Iterator[Problem]:
        own = manifest.from_.base.package_manager
        if own is not self.manager:
            for name in steps:
                message = f"{manifest.from_.distro} installs packages with {own}, not {self.name}"
                yield Problem(loc=step_loc(name), message=message)

    @override
    def init(self, manifest: Manifest, steps: Mapping[str, Step]) -> list[Instruction]:
        # One RUN per step, so changing a step re-runs only it and the steps after it
        return [
            self.install(manifest, step.packages, what=f"build.{name}", stage=SYSTEM, env=step.environment)
            for name, step in steps.items()
        ]
