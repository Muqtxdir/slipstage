# SPDX-License-Identifier: AGPL-3.0-or-later

from enum import StrEnum


class Distro(StrEnum):
    """
    A distro system-images publishes bases for: `from.distro`. What each publishes is in `slipstage.distros`.
    """

    DEBIAN = "debian"
    UBUNTU = "ubuntu"
    FEDORA = "fedora"
    OPENSUSE = "opensuse"
    ARCHLINUX = "archlinux"
