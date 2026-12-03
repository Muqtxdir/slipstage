# SPDX-License-Identifier: AGPL-3.0-or-later

from enum import StrEnum


class Registry(StrEnum):
    """
    A registry with every base and tools image: system-images pushes each tag to both.
    """

    GHCR = "ghcr.io"
    QUAY = "quay.io"

    def image(self, name: str) -> str:
        """
        A system-images image here, by name: `debian:lts`, `systemd-repart:latest`.
        """
        return f"{self}/slipspace-infra/system-images/{name}"
