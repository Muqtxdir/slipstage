# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Debian bases. They use apt and package snapd.
"""

from typing import Final

from slipstage.distros.base import BaseDistro
from slipstage.enums import Distro, PackageManager

DEBIAN: Final = BaseDistro(
    name=Distro.DEBIAN,
    package_manager=PackageManager.APT,
    snapd=True,
    flatpak=True,
)
