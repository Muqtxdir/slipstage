# SPDX-License-Identifier: AGPL-3.0-or-later
"""
apt steps install debs on Debian and Ubuntu.

In slipstage.yaml:

    build:
      tools:
        plugin: apt
        packages:
          - git
          - htop
"""

from typing import Annotated, Literal

from pydantic import Field

from slipstage.enums import PluginName
from slipstage.manifest.steps.base import Step


class AptStep(Step):
    """
    Debs to install with `apt-get install`.
    """

    plugin: Literal[PluginName.APT]
    # Matches git, libstdc++6, python3.12 and perl:any, but not -x or a/b
    packages: list[Annotated[str, Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._+:-]*$")]] = Field(min_length=1)
