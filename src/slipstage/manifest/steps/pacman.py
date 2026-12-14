# SPDX-License-Identifier: AGPL-3.0-or-later
"""
pacman steps install packages and groups on Arch Linux.

In slipstage.yaml:

    build:
      desktop:
        plugin: pacman
        packages:
          - gnome
          - firefox
"""

from typing import Annotated, Literal

from pydantic import Field

from slipstage.enums import PluginName
from slipstage.manifest.steps.base import Step


class PacmanStep(Step):
    """
    Packages and groups to install with pacman.
    """

    plugin: Literal[PluginName.PACMAN]
    # makepkg's rule: lowercase letters, digits and @._+-, not starting with - or .
    packages: list[Annotated[str, Field(pattern=r"^[a-z0-9@_+][a-z0-9@._+-]*$")]] = Field(min_length=1)
