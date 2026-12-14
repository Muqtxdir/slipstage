# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Distros that slipstage/images publishes bases for, one module per distro.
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
All distros, keyed by name.
"""

__all__ = ["ARCHLINUX", "DEBIAN", "DISTROS", "FEDORA", "UBUNTU", "BaseDistro"]
