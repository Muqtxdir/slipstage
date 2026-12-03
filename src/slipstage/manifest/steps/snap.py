# SPDX-License-Identifier: AGPL-3.0-or-later
"""
snap steps: snaps seeded for snapd to install on first boot.
"""

from typing import Annotated, Literal

from pydantic import Field

from slipstage.enums import PluginName
from slipstage.manifest.steps.base import Step


class SnapStep(Step):
    """
    Snaps `snap prepare-image` seeds.
    """

    plugin: Literal[PluginName.SNAP]
    # <name> or <name>//<channel>, like firefox//edge
    packages: list[
        Annotated[str, Field(pattern=r"^[a-z0-9](-?[a-z0-9])*(//[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+){0,2})?$")]
    ] = Field(min_length=1)
