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
