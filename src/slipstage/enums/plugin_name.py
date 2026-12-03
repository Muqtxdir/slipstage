# SPDX-License-Identifier: AGPL-3.0-or-later

from enum import StrEnum


class PluginName(StrEnum):
    """
    The plugin that installs a step's packages: a step's `plugin` key.
    """

    APT = "apt"
    DNF = "dnf"
    PACMAN = "pacman"
    SNAP = "snap"
    FLATPAK = "flatpak"
