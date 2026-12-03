# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The distros slipstage/images publishes bases for: one module each, a `BaseDistro` with its own data.
"""

from collections.abc import Mapping
from typing import Final

from slipstage.distros.archlinux import ARCHLINUX
from slipstage.distros.base import BaseDistro
from slipstage.distros.debian import DEBIAN
from slipstage.distros.fedora import FEDORA
from slipstage.distros.ubuntu import UBUNTU
from slipstage.enums import Distro

DISTROS: Final[Mapping[Distro, BaseDistro]] = {d.name: d for d in (DEBIAN, UBUNTU, FEDORA, ARCHLINUX)}
"""
Every distro, by name.
"""

__all__ = ["ARCHLINUX", "DEBIAN", "DISTROS", "FEDORA", "UBUNTU", "BaseDistro"]
