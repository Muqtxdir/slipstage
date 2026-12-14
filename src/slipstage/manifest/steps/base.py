# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Fields shared by every step: a plugin, packages and an environment for its commands.

In slipstage.yaml:

    build:
      tools:
        plugin: apt
        environment:
          LANG: C.UTF-8
        packages:
          - git
"""

from typing import Annotated

from pydantic import BeforeValidator, Field

from slipstage.enums import PluginName
from slipstage.manifest.base import Model

type StepName = Annotated[str, Field(pattern=r"^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$")]
"""
Lowercase letters, digits and hyphens, up to 63 characters.
"""

type EnvName = Annotated[str, Field(pattern=r"^[A-Za-z_][A-Za-z0-9_]*$")]


def _scalar_text(value: object) -> object:
    """
    Turn a YAML number or boolean back into its text, such as `true` or `1.5`. Other values pass through.
    """
    # Check bool first, since bool is a subclass of int
    match value:
        case bool():
            return str(value).lower()
        case int() | float():
            return str(value)
        case _:
            return value


type EnvValue = Annotated[str, BeforeValidator(_scalar_text), Field(pattern=r"^[^\n\r]*$")]
"""
A single-line string, number or boolean, stored as text.
"""


class Step(Model):
    """
    Packages for one plugin to install. Each plugin's step model narrows `plugin` and the package format.
    """

    plugin: PluginName
    environment: dict[EnvName, EnvValue] = Field(
        default_factory=dict, description="variables for its commands, not written to the system"
    )
    packages: list[str] = Field(min_length=1)
