# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The dnf plugin: rpms and groups on Fedora.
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
    A RUN installing rpms and groups with dnf, keeping its downloads, in `stage`; `env` comes last, to override.
    """
    # one set of caches per stage, as stages build in parallel, and per base and arch, as their packages differ
    key = f"{manifest.from_.distro}-{manifest.from_.release}-{manifest.arch}"
    return Run(
        what=what,
        argv=["dnf", "-y", "--setopt=keepcache=True", "install", *packages],
        # no kernel-install or initramfs hooks: the esp stage makes the ukis once, at the end
        env={"KERNEL_INSTALL_BYPASS": "1", "INITRD": "No", **(env or {})},
        mounts=[
            Mount(target="/var/cache/libdnf5", cache=f"slipstage-{stage}-dnf-cache-{key}"),
            Mount(target="/var/log"),
        ],
    )


class DnfPlugin(Plugin):
    """
    Installs rpms and groups with `dnf install`, one RUN per step, in file order.
    """

    name: ClassVar[PluginName] = PluginName.DNF

    @override
    def rules(self, manifest: Manifest, steps: Mapping[str, Step]) -> Iterator[Problem]:
        own = manifest.from_.base.package_manager
        if own is not PackageManager.DNF:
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
