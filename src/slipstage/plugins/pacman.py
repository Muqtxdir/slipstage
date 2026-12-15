# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The pacman plugin, for packages and groups on Arch Linux.
"""

from collections.abc import Mapping, Sequence
from typing import ClassVar, override

from slipstage.enums import PackageManager, PluginName
from slipstage.manifest import Manifest
from slipstage.plugins.base import Mount, Run
from slipstage.plugins.base.packages import PackagePlugin


class PacmanPlugin(PackagePlugin):
    """
    Installs packages and groups with `pacman -Syu`, one RUN per step in file order.
    """

    name: ClassVar[PluginName] = PluginName.PACMAN
    manager: ClassVar[PackageManager] = PackageManager.PACMAN

    @override
    def install(
        self, manifest: Manifest, packages: Sequence[str], what: str, stage: str, env: Mapping[str, str] | None = None
    ) -> Run:
        # Separate caches per stage, since stages build in parallel
        key = self.key(manifest)
        return Run(
            what=what,
            # Always -Syu, because Arch Linux doesn't support partial upgrades
            argv=["pacman", "-Syu", "--noconfirm", "--needed", *packages],
            # Skip kernel-install and initramfs hooks. The ESP stage builds the UKIs once, at the end
            env={"KERNEL_INSTALL_BYPASS": "1", **(env or {})},
            mounts=[
                Mount(target="/var/lib/pacman/sync", cache=f"slipstage-{stage}-pacman-sync-{key}"),
                Mount(target="/var/cache/pacman/pkg", cache=f"slipstage-{stage}-pacman-cache-{key}"),
                Mount(target="/var/log"),
            ],
        )
