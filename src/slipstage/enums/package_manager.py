# SPDX-License-Identifier: AGPL-3.0-or-later

from enum import StrEnum


class PackageManager(StrEnum):
    """
    The package manager a distro's bases install packages with.
    """

    APT = "apt"
    DNF = "dnf"
    PACMAN = "pacman"
