# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Ubuntu bases. They use apt and package snapd.
"""

from typing import Final

from slipstage.distros.base import BaseDistro
from slipstage.enums import Distro, PackageManager

UBUNTU: Final = BaseDistro(
    name=Distro.UBUNTU,
    package_manager=PackageManager.APT,
    snapd=True,
    flatpak=True,
)
