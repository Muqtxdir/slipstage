# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Base class for the manifest models.
"""

from pydantic import BaseModel, ConfigDict


class Model(BaseModel):
    """
    Frozen, rejects unknown keys and strips strings. Fields accept their YAML or Python name.
    """

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        str_strip_whitespace=True,
        validate_by_alias=True,
        validate_by_name=True,
    )
