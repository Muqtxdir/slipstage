# SPDX-License-Identifier: AGPL-3.0-or-later
"""
`from`: the base system image.

In slipstage.yaml:

    from:
      distro: debian  # debian, ubuntu, fedora or archlinux
      release: lts    # lts, latest or devel: the channels slipstage/images publishes it under
"""

from typing import Self, override

from pydantic import model_validator
from pydantic_core import PydanticCustomError

from slipstage.distros import DISTROS, BaseDistro
from slipstage.enums import Distro, Registry, Release
from slipstage.manifest.base import Model


class Source(Model):
    """
    The system image a system is built on: a distro and one of the channels it's published under.
    """

    distro: Distro
    release: Release

    @model_validator(mode="after")
    def _found(self) -> Self:
        """
        Only a channel the distro has an image for.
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
        What slipstage/images publishes for the distro.
        """
        return DISTROS[self.distro]

    def reference(self, registry: Registry | None = None) -> str:
        """
        The image to pull, from `registry` (the distro's primary one by default).
        """
        return self.base.image(self.release, registry)

    @override
    def __str__(self) -> str:
        return f"{self.distro}:{self.release}"
