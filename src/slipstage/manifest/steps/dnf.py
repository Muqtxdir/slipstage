# SPDX-License-Identifier: AGPL-3.0-or-later
"""
dnf steps install rpms and groups on Fedora.

In slipstage.yaml:

    build:
      desktop:
        plugin: dnf
        packages:
          - "@kde-desktop-environment"
          - firefox
"""

from typing import Annotated, Literal

from pydantic import Field

from slipstage.enums import PluginName
from slipstage.manifest.steps.base import Step


class DnfStep(Step):
    """
    rpms or `@group`s to install with `dnf install`.
    """

    plugin: Literal[PluginName.DNF]
    # Matches git, libstdc++, python3.12 and @kde-desktop-environment, but not -x or a/b
    packages: list[Annotated[str, Field(pattern=r"^@?[A-Za-z0-9][A-Za-z0-9._+:-]*$")]] = Field(min_length=1)
