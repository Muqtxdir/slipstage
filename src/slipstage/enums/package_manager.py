# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Package managers used by the bases.
"""

from enum import StrEnum


class PackageManager(StrEnum):
    """
    The package manager a distro's bases use.
    """

    APT = "apt"
    DNF = "dnf"
    PACMAN = "pacman"
