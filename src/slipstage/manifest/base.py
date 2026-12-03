# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The base every manifest model shares.
"""

from pydantic import BaseModel, ConfigDict


class Model(BaseModel):
    """
    Frozen, rejects unknown keys, strips strings; fields are read by their YAML name or their Python one.
    """

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        str_strip_whitespace=True,
        validate_by_alias=True,
        validate_by_name=True,
    )
