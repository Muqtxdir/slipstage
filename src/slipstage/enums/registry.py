# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Registries that host slipstage/images.
"""

from enum import StrEnum


class Registry(StrEnum):
    """
    A registry that hosts every base and tools image. slipstage/images pushes each tag to both.
    """

    GHCR = "ghcr.io"
    QUAY = "quay.io"

    def image(self, name: str) -> str:
        """
        Return the reference in this registry for a slipstage/images image such as `debian:lts`.
        """
        return f"{self}/slipstage/images/{name}"
