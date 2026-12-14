# SPDX-License-Identifier: AGPL-3.0-or-later
"""
flatpak steps install apps and runtimes from Flathub.

In slipstage.yaml:

    build:
      themes:
        plugin: flatpak
        packages:
          - org.gtk.Gtk3theme.Yaru
"""

from typing import Annotated, Literal

from pydantic import Field

from slipstage.enums import PluginName
from slipstage.manifest.steps.base import Step


class FlatpakStep(Step):
    """
    Apps and runtimes to install from Flathub with `flatpak install --system`.
    """

    plugin: Literal[PluginName.FLATPAK]
    # <app-id> or <app-id>//<branch>, such as org.gtk.Gtk3theme.Yaru
    packages: list[
        Annotated[
            str,
            Field(pattern=r"^[A-Za-z_][A-Za-z0-9_-]*(\.[A-Za-z_][A-Za-z0-9_-]*){2,}(//[A-Za-z0-9_][A-Za-z0-9_.-]*)?$"),
        ]
    ] = Field(min_length=1)
