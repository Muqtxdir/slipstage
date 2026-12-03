# SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Final

from slipstage.distros.base import BaseDistro
from slipstage.enums import Distro, PackageManager, Release

FEDORA: Final = BaseDistro(
    name=Distro.FEDORA,
    # Fedora has no long-term release
    releases=frozenset({Release.LATEST, Release.DEVEL}),
    package_manager=PackageManager.DNF,
    snapd=True,
    flatpak=True,
)
