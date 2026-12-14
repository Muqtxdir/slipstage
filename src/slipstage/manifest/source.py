# SPDX-License-Identifier: AGPL-3.0-or-later
"""
`from`: the base image.

In slipstage.yaml:

    from:
      distro: debian  # debian, ubuntu, fedora or archlinux
      release: lts    # lts, latest or devel
"""

from typing import Self, override

from pydantic import model_validator
from pydantic_core import PydanticCustomError

from slipstage.distros import DISTROS, BaseDistro
from slipstage.enums import Distro, Registry, Release
from slipstage.errors import InvalidManifestError, Problem
from slipstage.manifest.base import Model


class Source(Model):
    """
    The base image, given as a distro and a release channel.
    """

    distro: Distro
    release: Release

    @model_validator(mode="after")
    def _found(self) -> Self:
        """
        Reject a release the distro isn't published for.
        """
        if self.release not in self.base.releases:
            raise PydanticCustomError(
                "Not-Found",  # noqa: EM101
                "{distro}:{release} not found; {distro} has {releases}",
                {
                    "distro": str(self.distro),
                    "releases": ", ".join(r for r in Release if r in self.base.releases),
                    "release": str(self.release),
                },
            )
        return self

    @property
    def base(self) -> BaseDistro:
        """
        The distro's data.
        """
        return DISTROS[self.distro]

    def registry(self, picked: Registry | None = None) -> Registry:
        """
        Return the registry to pull from: `picked` if given, otherwise the distro's default.

        Raises InvalidManifestError if the base isn't published to `picked`.
        """
        if picked is None:
            return self.base.default_registry
        if picked not in self.base.registries:
            published = ", ".join(sorted(self.base.registries))
            problem = Problem(
                loc=("from",), message=f"{self} isn't published to {picked}; {self.distro} is on {published}"
            )
            raise InvalidManifestError([problem])
        return picked

    def reference(self, registry: Registry | None = None) -> str:
        """
        Return the image reference to pull, from `registry` or the distro's default.
        """
        return self.base.image(self.release, registry)

    @override
    def __str__(self) -> str:
        return f"{self.distro}:{self.release}"
