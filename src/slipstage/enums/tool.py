# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Tools images.
"""

from enum import StrEnum

from slipstage.enums.registry import Registry


class Tool(StrEnum):
    """
    A tools image from slipstage/images. One image serves every base and runs on the host's architecture.
    """

    SNAP_PREPARE_IMAGE = "snap-prepare-image"
    SYSTEMD_REPART = "systemd-repart"

    def image(self, registry: Registry) -> str:
        """
        Return the tool's `latest` image in `registry`.
        """
        return registry.image(f"{self}:latest")
