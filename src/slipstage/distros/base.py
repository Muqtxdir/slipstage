# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The data model every distro module fills in.
"""

from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from slipstage.enums import Arch, Distro, PackageManager, Registry, Release


class BaseDistro(BaseModel):
    """
    The bases slipstage/images publishes for one distro.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: Distro
    releases: frozenset[Release] = Field(
        default=frozenset(Release), min_length=1, description="channels it is published under"
    )
    platforms: frozenset[Arch] = Field(default=frozenset(Arch), description="arches its bases are built for")
    registries: frozenset[Registry] = Field(
        default=frozenset(Registry), min_length=1, description="registries its bases are published to"
    )
    default_registry: Registry = Field(default=Registry.GHCR, description="used unless another is picked")
    package_manager: PackageManager = Field(description="what its bases install packages with")
    snapd: bool = Field(default=False, description="packages snapd itself")
    flatpak: bool = Field(default=False, description="packages flatpak itself")

    @model_validator(mode="after")
    def _default_is_published(self) -> Self:
        """
        Check that the default registry is one of the registries.
        """
        if self.default_registry not in self.registries:
            msg = f"{self.name}'s default registry {self.default_registry} isn't one of its registries"
            raise ValueError(msg)
        return self

    def image(self, release: Release, registry: Registry | None = None) -> str:
        """
        Return the image reference for a release, from `registry` or the default registry.
        """
        return (registry or self.default_registry).image(f"{self.name}:{release}")
