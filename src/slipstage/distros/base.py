# SPDX-License-Identifier: AGPL-3.0-or-later

from pydantic import BaseModel, ConfigDict, Field

from slipstage.enums import Arch, Distro, PackageManager, Registry, Release


class BaseDistro(BaseModel):
    """
    A distro's bases, as slipstage/images publishes them.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: Distro
    releases: frozenset[Release] = Field(
        default=frozenset(Release), min_length=1, description="channels it is published under"
    )
    platforms: frozenset[Arch] = Field(default=frozenset(Arch), description="arches its bases are built for")
    primary_registry: Registry = Field(default=Registry.GHCR, description="where bases are pulled from")
    secondary_registry: Registry = Field(default=Registry.QUAY, description="the mirror")
    package_manager: PackageManager = Field(description="what its bases install packages with")
    snapd: bool = Field(default=False, description="packages snapd itself")
    flatpak: bool = Field(default=False, description="packages flatpak itself")

    def image(self, release: Release, registry: Registry | None = None) -> str:
        """
        A release's image reference, from the primary registry by default.
        """
        return (registry or self.primary_registry).image(f"{self.name}:{release}")
