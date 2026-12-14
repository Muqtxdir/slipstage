# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The data model every distro module fills in.
"""

from pydantic import BaseModel, ConfigDict, Field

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
    package_manager: PackageManager = Field(description="what its bases install packages with")
    snapd: bool = Field(default=False, description="packages snapd itself")
    snap_link: bool = Field(default=False, description="classic snaps need /snap linked to /var/lib/snapd/snap")
    flatpak: bool = Field(default=False, description="packages flatpak itself")

    def image(self, release: Release, registry: Registry) -> str:
        """
        Return the image reference for a release in `registry`.
        """
        return registry.image(f"{self.name}:{release}")
