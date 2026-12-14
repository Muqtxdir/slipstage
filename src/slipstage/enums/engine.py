# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Supported container engines.
"""

from enum import StrEnum


class Engine(StrEnum):
    """
    A container engine.
    """

    DOCKER = "docker"
    PODMAN = "podman"

    @property
    def tmpfs_size(self) -> str:
        """
        The tmpfs size option for this engine's builder.

        BuildKit (Docker) takes `size=` and buildah (Podman) takes `tmpfs-size=`.
        """
        match self:
            case Engine.DOCKER:
                return "size"
            case Engine.PODMAN:
                return "tmpfs-size"
