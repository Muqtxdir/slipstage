# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The snap plugin, which seeds snaps for snapd to install on first boot.
"""

from collections.abc import Iterator, Mapping, Sequence
from typing import ClassVar, override

from slipstage.enums import Distro, PackageManager, PluginName, Tool
from slipstage.errors import PluginError, Problem
from slipstage.manifest import Manifest, Step
from slipstage.plugins import apt, dnf, pacman
from slipstage.plugins.base import SYSTEM, Copy, Instruction, Mount, Plugin, Run, Stage, step_loc


class SnapPlugin(Plugin):
    """
    Seeds all snap steps with a single `snap prepare-image` in a dedicated stage.

    The steps' environments are merged for that command, so steps that set the same variable must agree.
    """

    name: ClassVar[PluginName] = PluginName.SNAP
    # The plugin's stage, and the seed it writes under /out for the system to copy
    stage: ClassVar[str] = "snaps"
    seed: ClassVar[str] = "/var/lib/snapd/seed"

    @override
    def rules(self, manifest: Manifest, steps: Mapping[str, Step]) -> Iterator[Problem]:
        if not manifest.from_.base.snapd:
            first = next(iter(steps))
            message = f"snap steps need snapd, which {manifest.from_.distro} doesn't package itself"
            yield Problem(loc=step_loc(first), message=message)
        set_in: dict[str, tuple[str, str]] = {}
        for name, step in steps.items():
            for variable, value in step.environment.items():
                other, first_value = set_in.setdefault(variable, (name, value))
                if first_value != value:
                    message = (
                        f"{variable} is {first_value!r} in build.{other}: snap steps install as one command, so"
                        " their environments must agree"
                    )
                    yield Problem(loc=(*step_loc(name), "environment", variable), message=message)

    @override
    def new(self, manifest: Manifest, steps: Mapping[str, Step]) -> Stage:
        snaps: list[str] = []
        environment: dict[str, str] = {}
        for step in steps.values():
            # slipstage.yaml writes a channel as name//channel, and prepare-image expects name=channel
            snaps += [f"--snap={snap.replace('//', '=', 1)}" for snap in step.packages]
            environment |= step.environment
        # All steps go into one prepare-image, because a second run would replace the first's seed.yaml. Downloads
        # stay in a cache mount, so the stage holds the seed without the snap files
        prepare = Run(
            what=", ".join(f"build.{name}" for name in steps),
            argv=[
                "snap",
                "prepare-image",
                "--classic",
                f"--arch={manifest.arch}",
                *snaps,
                "/usr/share/snapd/models/generic-classic.model",
                "/out",
            ],
            env=environment,
            mounts=[Mount(target=f"/out{self.seed}/snaps", cache=self.downloads(manifest))],
        )
        # A tools image with a plain FROM, so it runs natively
        return Stage(
            name=self.stage,
            from_=Tool.SNAP_PREPARE_IMAGE,
            about=f"snap steps, making /out{self.seed}",
            instructions=[prepare],
        )

    @override
    def end(self, manifest: Manifest, steps: Mapping[str, Step]) -> list[Instruction]:
        instructions: list[Instruction] = [
            self.install(manifest, ["snapd"], what="snapd: installs the seeded snaps on first boot", stage=SYSTEM)
        ]
        if manifest.from_.distro is Distro.FEDORA:
            link = ["ln", "-sfn", "/var/lib/snapd/snap", "/snap"]
            instructions.append(Run(what="snapd on fedora: classic snaps need /snap", argv=link))
        # Copy the seed, then the snap files seed.yaml lists, from the download cache
        downloads = "/run/slipstage/snap-cache"
        copy = (
            f"mkdir -p {self.seed}/snaps"
            f" && for f in $(sed -n 's/^ *file: //p' {self.seed}/seed.yaml);"
            f" do cp {downloads}/$f {self.seed}/snaps/; done"
        )
        instructions += [
            Copy(stage=self.stage, source=f"/out{self.seed}", target=self.seed),
            Run(
                what="snap seed: the snap files the seed names, from the download cache",
                argv=["sh", "-c", copy],
                mounts=[Mount(target=downloads, cache=self.downloads(manifest))],
            ),
        ]
        return instructions

    def downloads(self, manifest: Manifest) -> str:
        """
        The download cache id. Snaps only differ by arch.
        """
        return f"slipstage-snaps-{manifest.arch}"

    def install(self, manifest: Manifest, packages: Sequence[str], what: str, stage: str) -> Run:
        """
        Return a RUN that installs `packages` in `stage` with the base's package manager.
        """
        # check() already rejects this, but a manifest may skip the check
        if not manifest.from_.base.snapd:
            msg = f"no snaps on {manifest.from_.distro}: it doesn't package snapd"
            raise PluginError(msg)
        match manifest.from_.base.package_manager:
            case PackageManager.APT:
                return apt.install(manifest, packages, what, stage)
            case PackageManager.DNF:
                return dnf.install(manifest, packages, what, stage)
            case PackageManager.PACMAN:
                return pacman.install(manifest, packages, what, stage)
