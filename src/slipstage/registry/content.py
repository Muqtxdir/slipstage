# SPDX-License-Identifier: AGPL-3.0-or-later
"""
OCI descriptors and manifests.
"""

import hashlib
from typing import Annotated, Final, Self

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from slipstage.registry.constants import DIGEST_PATTERN, EMPTY_CONFIG_DATA, EMPTY_CONFIG_MEDIA_TYPE, MANIFEST_MEDIA_TYPE

type Digest = Annotated[str, Field(pattern=DIGEST_PATTERN)]


class _Content(BaseModel):
    """
    Frozen, with OCI's camelCase names.
    """

    model_config = ConfigDict(
        frozen=True, alias_generator=to_camel, validate_by_name=True, validate_by_alias=True, serialize_by_alias=True
    )


class Descriptor(_Content):
    """
    An OCI content descriptor.
    """

    media_type: str
    digest: Digest
    size: int = Field(ge=0)
    annotations: dict[str, str] | None = None

    @classmethod
    def of(cls, data: bytes, media_type: str) -> Self:
        """
        Describe `data`.
        """
        return cls(media_type=media_type, digest=f"sha256:{hashlib.sha256(data).hexdigest()}", size=len(data))


EMPTY_CONFIG: Final = Descriptor.of(EMPTY_CONFIG_DATA, EMPTY_CONFIG_MEDIA_TYPE)


class Manifest(_Content):
    """
    An OCI artifact manifest.
    """

    schema_version: int = 2
    media_type: str = MANIFEST_MEDIA_TYPE
    artifact_type: str
    config: Descriptor = EMPTY_CONFIG
    layers: list[Descriptor] = Field(min_length=1)
    annotations: dict[str, str] | None = None

    def body(self) -> bytes:
        """
        The manifest as JSON; push and digest these same bytes.
        """
        return self.model_dump_json(exclude_none=True).encode()


__all__ = ["EMPTY_CONFIG", "Descriptor", "Digest", "Manifest"]
