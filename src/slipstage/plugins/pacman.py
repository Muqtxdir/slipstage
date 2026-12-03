# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The pacman plugin: packages and groups on Arch Linux.
"""

from collections.abc import Iterator, Mapping, Sequence
from typing import ClassVar, override

from slipstage.enums import PackageManager, PluginName
from slipstage.errors import Problem
from slipstage.manifest import Manifest, Step
from slipstage.plugins.base import SYSTEM, Instruction, Mount, Plugin, Run, step_loc


def install(
    manifest: Manifest, packages: Sequence[str], what: str, stage: str, env: Mapping[str, str] | None = None
) -> Run:
    """
    A RUN installing packages and groups with pacman, in `stage`; `env` comes last, so it can override.
    """
    # one set of caches per stage, as stages build in parallel, and per base and arch, as their packages differ
    key = f"{manifest.from_.distro}-{manifest.from_.release}-{manifest.arch}"
    return Run(
        what=what,
        # -Syu: Arch Linux supports no partial upgrades
        argv=["pacman", "-Syu", "--noconfirm", "--needed", *packages],
        # no kernel-install or initramfs hooks: the esp stage makes the ukis once, at the end
        env={"KERNEL_INSTALL_BYPASS": "1", **(env or {})},
        mounts=[
            Mount(target="/var/lib/pacman/sync", cache=f"slipstage-{stage}-pacman-sync-{key}"),
            Mount(target="/var/cache/pacman/pkg", cache=f"slipstage-{stage}-pacman-cache-{key}"),
            Mount(target="/var/log"),
        ],
    )


class PacmanPlugin(Plugin):
    """
    Installs packages and groups with `pacman -Syu`, one RUN per step, in file order.
    """

    name: ClassVar[PluginName] = PluginName.PACMAN

    @override
    def rules(self, manifest: Manifest, steps: Mapping[str, Step]) -> Iterator[Problem]:
        own = manifest.from_.base.package_manager
        if own is not PackageManager.PACMAN:
            for name in steps:
                message = f"{manifest.from_.distro} installs packages with {own}, not {self.name}"
                yield Problem(loc=step_loc(name), message=message)

    @override
    def init(self, manifest: Manifest, steps: Mapping[str, Step]) -> list[Instruction]:
        # a RUN per step, in file order: a change re-runs only it and the steps after it
        return [
            install(manifest, step.packages, what=f"build.{name}", stage=SYSTEM, env=step.environment)
            for name, step in steps.items()
        ]
