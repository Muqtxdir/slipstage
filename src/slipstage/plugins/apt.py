# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The apt plugin, for debs on Debian and Ubuntu.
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
    Return a RUN that updates apt and installs `packages` in `stage`. `env` is applied last, to override defaults.
    """
    # Separate caches per stage, since stages build in parallel, and per base and arch, since packages differ
    key = f"{manifest.from_.distro}-{manifest.from_.release}-{manifest.arch}"
    return Run(
        what=what,
        # Pass packages to sh as arguments, never inside the command string
        argv=["sh", "-c", 'apt-get update && exec apt-get install -y "$@"', "apt", *packages],
        # Skip kernel-install and initramfs hooks. The ESP stage builds the UKIs once, at the end
        env={"KERNEL_INSTALL_BYPASS": "1", "INITRD": "No", "DEBIAN_FRONTEND": "noninteractive", **(env or {})},
        mounts=[
            Mount(target="/var/lib/apt/lists", cache=f"slipstage-{stage}-apt-lists-{key}"),
            Mount(target="/var/cache/apt", cache=f"slipstage-{stage}-apt-cache-{key}"),
            Mount(target="/var/log"),
        ],
    )


class AptPlugin(Plugin):
    """
    Installs debs with `apt-get install`, one RUN per step in file order.
    """

    name: ClassVar[PluginName] = PluginName.APT

    @override
    def rules(self, manifest: Manifest, steps: Mapping[str, Step]) -> Iterator[Problem]:
        own = manifest.from_.base.package_manager
        if own is not PackageManager.APT:
            for name in steps:
                message = f"{manifest.from_.distro} installs packages with {own}, not {self.name}"
                yield Problem(loc=step_loc(name), message=message)

    @override
    def init(self, manifest: Manifest, steps: Mapping[str, Step]) -> list[Instruction]:
        # One RUN per step, so changing a step re-runs only it and the steps after it
        return [
            install(manifest, step.packages, what=f"build.{name}", stage=SYSTEM, env=step.environment)
            for name, step in steps.items()
        ]
