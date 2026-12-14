# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The flatpak plugin, for apps and runtimes from Flathub.
"""

from collections.abc import Iterator, Mapping, Sequence
from typing import ClassVar, override

from slipstage.enums import PackageManager, PluginName
from slipstage.errors import Problem
from slipstage.manifest import Manifest, Step
from slipstage.plugins import apt, dnf, pacman
from slipstage.plugins.base import BASE, SYSTEM, Copy, Instruction, Plugin, Run, Stage, step_loc


class FlatpakPlugin(Plugin):
    """
    Installs each flatpak step with a separate `flatpak install --system` in a dedicated stage, so each is cached.
    """

    name: ClassVar[PluginName] = PluginName.FLATPAK
    # The plugin's stage, and the installation the system copies from it
    stage: ClassVar[str] = "flatpaks"
    installation: ClassVar[str] = "/var/lib/flatpak"

    @override
    def rules(self, manifest: Manifest, steps: Mapping[str, Step]) -> Iterator[Problem]:
        if not manifest.from_.base.flatpak:
            first = next(iter(steps))
            message = f"flatpak steps need flatpak, which {manifest.from_.distro} doesn't package itself"
            yield Problem(loc=step_loc(first), message=message)

    @override
    def new(self, manifest: Manifest, steps: Mapping[str, Step]) -> Stage:
        # No base ships flatpak or the Flathub remote, so install both first
        instructions: list[Instruction] = [
            self.install(manifest, ["flatpak"], what="flatpak", stage=self.stage),
            Run(
                what="flathub",
                argv=[
                    "flatpak",
                    "remote-add",
                    "--system",
                    "--if-not-exists",
                    "flathub",
                    "https://dl.flathub.org/repo/flathub.flatpakrepo",
                ],
            ),
        ]
        # One RUN per step keeps the layer cache. Later steps skip runtimes that are already installed
        for name, step in steps.items():
            argv = ["flatpak", "install", "--system", "--noninteractive", "-y", "flathub", *step.packages]
            instructions.append(Run(what=f"build.{name}", argv=argv, env=step.environment))
        instructions.append(
            Run(
                what="flatpak summaries: downloaded again when needed",
                argv=["rm", "-rf", f"{self.installation}/repo/tmp/cache"],
            )
        )
        return Stage(
            name=self.stage, from_=BASE, about=f"flatpak steps, making {self.installation}", instructions=instructions
        )

    @override
    def end(self, manifest: Manifest, steps: Mapping[str, Step]) -> list[Instruction]:
        # Install flatpak to run the apps, then copy in the installation, including the Flathub remote
        return [
            self.install(manifest, ["flatpak"], what="flatpak: runs the installed apps", stage=SYSTEM),
            Copy(stage=self.stage, source=self.installation, target=self.installation),
        ]

    def install(self, manifest: Manifest, packages: Sequence[str], what: str, stage: str) -> Run:
        """
        Return a RUN that installs `packages` in `stage` with the base's package manager.
        """
        match manifest.from_.base.package_manager:
            case PackageManager.APT:
                return apt.install(manifest, packages, what, stage)
            case PackageManager.DNF:
                return dnf.install(manifest, packages, what, stage)
            case PackageManager.PACMAN:
                return pacman.install(manifest, packages, what, stage)
