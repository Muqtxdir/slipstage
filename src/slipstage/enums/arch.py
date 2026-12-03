# SPDX-License-Identifier: AGPL-3.0-or-later

from enum import StrEnum


class Arch(StrEnum):
    """
    A CPU architecture the bases are built for, by its OCI platform name.
    """

    AMD64 = "amd64"
    ARM64 = "arm64"

    @property
    def systemd(self) -> str:
        """
        The arch as systemd names it: repart picks the root partition's GPT type from it.
        """
        return _SYSTEMD[self]

    @property
    def platform(self) -> str:
        """
        The OCI platform: `linux/<arch>`.
        """
        return f"linux/{self}"


_SYSTEMD: dict[Arch, str] = {Arch.AMD64: "x86-64", Arch.ARM64: "arm64"}
