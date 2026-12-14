# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Plugin names.
"""

from enum import StrEnum


class PluginName(StrEnum):
    """
    The plugin that installs a step's packages, set by the step's `plugin` key.
    """

    APT = "apt"
    DNF = "dnf"
    PACMAN = "pacman"
    SNAP = "snap"
    FLATPAK = "flatpak"
