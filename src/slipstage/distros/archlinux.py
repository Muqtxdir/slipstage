# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Arch Linux bases. They use pacman and are built for amd64 only.
"""

from typing import Final

from slipstage.distros.base import BaseDistro
from slipstage.enums import Arch, Distro, PackageManager

ARCHLINUX: Final = BaseDistro(
    name=Distro.ARCHLINUX,
    platforms=frozenset({Arch.AMD64}),
    package_manager=PackageManager.PACMAN,
    flatpak=True,
)
