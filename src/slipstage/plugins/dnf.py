# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The dnf plugin, for rpms and groups on Fedora.
"""

from collections.abc import Mapping, Sequence
from typing import ClassVar, override

from slipstage.enums import PackageManager, PluginName
from slipstage.manifest import Manifest
from slipstage.plugins.base import Mount, Run
from slipstage.plugins.base.packages import PackagePlugin


class DnfPlugin(PackagePlugin):
    """
    Installs rpms and groups with `dnf install`, one RUN per step in file order.
    """

    name: ClassVar[PluginName] = PluginName.DNF
    manager: ClassVar[PackageManager] = PackageManager.DNF

    @override
    def install(
        self, manifest: Manifest, packages: Sequence[str], what: str, stage: str, env: Mapping[str, str] | None = None
    ) -> Run:
        # Separate caches per stage, since stages build in parallel
        key = self.key(manifest)
        return Run(
            what=what,
            argv=["dnf", "-y", "--setopt=keepcache=True", "install", *packages],
            # Skip kernel-install and initramfs hooks. The ESP stage builds the UKIs once, at the end
            env={"KERNEL_INSTALL_BYPASS": "1", "INITRD": "No", **(env or {})},
            mounts=[
                Mount(target="/var/cache/libdnf5", cache=f"slipstage-{stage}-dnf-cache-{key}"),
                Mount(target="/var/log"),
            ],
        )
