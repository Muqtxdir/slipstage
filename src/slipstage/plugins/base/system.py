# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Installing packages with whichever package manager the base has, for plugins that need a tool from the distro.
"""

from collections.abc import Sequence

from slipstage.enums import PackageManager
from slipstage.manifest import Manifest
from slipstage.plugins.apt import AptPlugin
from slipstage.plugins.base import Run
from slipstage.plugins.dnf import DnfPlugin
from slipstage.plugins.pacman import PacmanPlugin


def install(manifest: Manifest, packages: Sequence[str], what: str, stage: str) -> Run:
    """
    Return a RUN that installs `packages` in `stage` with the base's package manager.
    """
    match manifest.from_.base.package_manager:
        case PackageManager.APT:
            return AptPlugin().install(manifest, packages, what, stage)
        case PackageManager.DNF:
            return DnfPlugin().install(manifest, packages, what, stage)
        case PackageManager.PACMAN:
            return PacmanPlugin().install(manifest, packages, what, stage)
