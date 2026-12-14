# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Fedora bases. They use dnf, package snapd, need the /snap link and have no lts release.
"""

from typing import Final

from slipstage.distros.base import BaseDistro
from slipstage.enums import Distro, PackageManager, Release

FEDORA: Final = BaseDistro(
    name=Distro.FEDORA,
    releases=frozenset({Release.LATEST, Release.DEVEL}),
    package_manager=PackageManager.DNF,
    snapd=True,
    snap_link=True,
    flatpak=True,
)
