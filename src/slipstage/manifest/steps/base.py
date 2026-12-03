# SPDX-License-Identifier: AGPL-3.0-or-later
"""
What every step has: a plugin, packages and an environment for its commands.
"""

from typing import Annotated

from pydantic import BeforeValidator, Field

from slipstage.enums import PluginName
from slipstage.manifest.base import Model

type StepName = Annotated[str, Field(pattern=r"^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$")]
"""
Lowercase letters, digits and -, up to 63: it names cache mounts and error messages.
"""

type EnvName = Annotated[str, Field(pattern=r"^[A-Za-z_][A-Za-z0-9_]*$")]


def _scalar_text(value: object) -> object:
    """
    A YAML scalar as YAML writes it: `true`, `1`, `1.5`. Anything else is left to fail as a string.
    """
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, int | float):
        return str(value)
    return value


type EnvValue = Annotated[str, BeforeValidator(_scalar_text), Field(pattern=r"^[^\n\r]*$")]
"""
One line: a string, number or boolean, kept as text.
"""


class Step(Model):
    """
    Packages one plugin installs. Each plugin's step narrows `plugin` and what a package is.
    """

    plugin: PluginName
    environment: dict[EnvName, EnvValue] = Field(
        default_factory=dict, description="variables for its commands, not written to the system"
    )
    packages: list[str] = Field(min_length=1)
