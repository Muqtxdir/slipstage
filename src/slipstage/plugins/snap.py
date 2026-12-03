# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The snap plugin: snaps seeded for snapd to install on first boot.
"""

from collections.abc import Iterator, Mapping, Sequence
from typing import ClassVar, override

from slipstage.enums import Distro, PackageManager, PluginName
from slipstage.errors import PluginError, Problem
from slipstage.manifest import Manifest, Step
from slipstage.plugins import apt, dnf
from slipstage.plugins.base import SYSTEM, Copy, Instruction, Mount, Plugin, Run, Stage, step_loc


class SnapPlugin(Plugin):
    """
    Seeds every snap step with one `snap prepare-image`, in a stage of its own.

    The steps' environments are merged for that one command, so where two steps set a variable, they must agree.
    """

    name: ClassVar[PluginName] = PluginName.SNAP
    # its own stage, and the seed it makes there under /out, which the system copies in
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
            # a channel is name//channel in slipstage.yaml, name=channel to prepare-image
            snaps += [f"--snap={snap.replace('//', '=', 1)}" for snap in step.packages]
            environment |= step.environment
        # every step in one prepare-image: a second would replace the first's seed.yaml. the downloads stay in a
        # cache mount, so the stage has the seed without its snaps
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
        # a tools image: a plain FROM, so it runs natively
        image = manifest.from_.base.primary_registry.image("snap-prepare-image:latest")
        return Stage(name=self.stage, from_=image, about=f"snap steps, making /out{self.seed}", instructions=[prepare])

    @override
    def end(self, manifest: Manifest, steps: Mapping[str, Step]) -> list[Instruction]:
        instructions: list[Instruction] = [
            self.install(manifest, ["snapd"], what="snapd: installs the seeded snaps on first boot", stage=SYSTEM)
        ]
        if manifest.from_.distro is Distro.FEDORA:
            link = ["ln", "-sfn", "/var/lib/snapd/snap", "/snap"]
            instructions.append(Run(what="snapd on fedora: classic snaps need /snap", argv=link))
        # the seed, then the snaps seed.yaml names, from the download cache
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
        The download cache's id: a snap differs by arch only.
        """
        return f"slipstage-snaps-{manifest.arch}"

    def install(self, manifest: Manifest, packages: Sequence[str], what: str, stage: str) -> Run:
        """
        A RUN installing `packages` in `stage` with the base's own package manager.
        """
        match manifest.from_.base.package_manager:
            case PackageManager.APT:
                return apt.install(manifest, packages, what, stage)
            case PackageManager.DNF:
                return dnf.install(manifest, packages, what, stage)
            case PackageManager.PACMAN:
                # check() already refuses snap steps there: this stops a manifest that skipped it
                msg = f"no snaps on {manifest.from_.distro}: pacman has no snapd"
                raise PluginError(msg)
