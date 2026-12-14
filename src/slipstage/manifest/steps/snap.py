# SPDX-License-Identifier: AGPL-3.0-or-later
"""
snap steps seed snaps that snapd installs on first boot.

In slipstage.yaml:

    build:
      apps:
        plugin: snap
        packages:
          - firefox//edge
          - code
"""

from typing import Annotated, Literal

from pydantic import Field

from slipstage.enums import PluginName
from slipstage.manifest.steps.base import Step


class SnapStep(Step):
    """
    Snaps to seed with `snap prepare-image`.
    """

    plugin: Literal[PluginName.SNAP]
    # <name> or <name>//<channel>, such as firefox//edge
    packages: list[
        Annotated[str, Field(pattern=r"^[a-z0-9](-?[a-z0-9])*(//[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+){0,2})?$")]
    ] = Field(min_length=1)
