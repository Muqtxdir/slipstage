# SPDX-License-Identifier: AGPL-3.0-or-later

from enum import StrEnum


class Release(StrEnum):
    """
    A base's channel: `from.release`, and the tag its image is published under. Not every distro has each.
    """

    LTS = "lts"
    LATEST = "latest"
    DEVEL = "devel"
