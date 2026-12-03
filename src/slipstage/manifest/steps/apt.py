# SPDX-License-Identifier: AGPL-3.0-or-later
"""
apt steps: debs, on Debian and Ubuntu.
"""

from typing import Annotated, Literal

from pydantic import Field

from slipstage.enums import PluginName
from slipstage.manifest.steps.base import Step


class AptStep(Step):
    """
    Debs `apt-get install` installs.
    """

    plugin: Literal[PluginName.APT]
    # git, libstdc++6, python3.12, perl:any; never -x or a/b
    packages: list[Annotated[str, Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._+:-]*$")]] = Field(min_length=1)
