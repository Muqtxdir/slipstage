# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Release channels.
"""

from enum import StrEnum


class Release(StrEnum):
    """
    A release channel, set by `from.release` and used as the image tag. Not every distro has all three.
    """

    LTS = "lts"
    LATEST = "latest"
    DEVEL = "devel"
