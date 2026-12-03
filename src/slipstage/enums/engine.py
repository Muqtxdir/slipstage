# SPDX-License-Identifier: AGPL-3.0-or-later

from enum import StrEnum


class Engine(StrEnum):
    """
    A container engine slipstage builds with.
    """

    DOCKER = "docker"
    PODMAN = "podman"

    @property
    def tmpfs_size(self) -> str:
        """
        A tmpfs mount's size option, which the two builders spell differently.

        Docker builds with BuildKit, which takes `size=`; Podman builds with buildah, which takes `tmpfs-size=`.
        """
        return "size" if self is Engine.DOCKER else "tmpfs-size"
