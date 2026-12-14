# SPDX-License-Identifier: AGPL-3.0-or-later
"""
CPU architectures.
"""

from enum import StrEnum


class Arch(StrEnum):
    """
    A CPU architecture, named as in OCI platforms.
    """

    AMD64 = "amd64"
    ARM64 = "arm64"

    @property
    def systemd(self) -> str:
        """
        The architecture's systemd name. repart uses it to pick the root partition type.
        """
        match self:
            case Arch.AMD64:
                return "x86-64"
            case Arch.ARM64:
                return "arm64"

    @property
    def platform(self) -> str:
        """
        The OCI platform string, `linux/<arch>`.
        """
        return f"linux/{self}"
