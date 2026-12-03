# SPDX-License-Identifier: AGPL-3.0-or-later
"""
dnf steps: rpms and groups, on Fedora.
"""

from typing import Annotated, Literal

from pydantic import Field

from slipstage.enums import PluginName
from slipstage.manifest.steps.base import Step


class DnfStep(Step):
    """
    rpms or `@group`s `dnf install` installs.
    """

    plugin: Literal[PluginName.DNF]
    # git, libstdc++, python3.12, @kde-desktop-environment; never -x or a/b
    packages: list[Annotated[str, Field(pattern=r"^@?[A-Za-z0-9][A-Za-z0-9._+:-]*$")]] = Field(min_length=1)
