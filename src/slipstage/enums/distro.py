# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Supported distros.
"""

from enum import StrEnum


class Distro(StrEnum):
    """
    A distro with bases in slipstage/images, set by `from.distro`. Its data is in `slipstage.distros`.
    """

    DEBIAN = "debian"
    UBUNTU = "ubuntu"
    FEDORA = "fedora"
    ARCHLINUX = "archlinux"
