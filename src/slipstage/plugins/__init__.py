# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Plugins, one module each. `base` defines the interface they implement.
"""

from collections.abc import Iterator
from typing import Final

from slipstage.manifest import Manifest, Step
from slipstage.plugins.apt import AptPlugin
from slipstage.plugins.base import Plugin
from slipstage.plugins.dnf import DnfPlugin
from slipstage.plugins.flatpak import FlatpakPlugin
from slipstage.plugins.pacman import PacmanPlugin
from slipstage.plugins.snap import SnapPlugin

# All plugins, in the order their stages and instructions appear in the Containerfile
PLUGINS: Final[tuple[Plugin, ...]] = (SnapPlugin(), FlatpakPlugin(), AptPlugin(), DnfPlugin(), PacmanPlugin())


def in_use(manifest: Manifest) -> Iterator[tuple[Plugin, dict[str, Step]]]:
    """
    Yield each plugin that has steps in `manifest`, with those steps. Plugins without steps are skipped.
    """
    for plugin in PLUGINS:
        if steps := manifest.steps_of(plugin.name):
            yield plugin, steps


__all__ = ["PLUGINS", "in_use"]
