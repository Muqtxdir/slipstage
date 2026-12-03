# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Steps: one model per plugin, told apart by their `plugin` key.
"""

from typing import Annotated

from pydantic import Field

from slipstage.manifest.steps.apt import AptStep
from slipstage.manifest.steps.base import Step, StepName
from slipstage.manifest.steps.dnf import DnfStep
from slipstage.manifest.steps.flatpak import FlatpakStep
from slipstage.manifest.steps.pacman import PacmanStep
from slipstage.manifest.steps.snap import SnapStep

type AnyStep = Annotated[AptStep | DnfStep | PacmanStep | SnapStep | FlatpakStep, Field(discriminator="plugin")]
"""
A step of any plugin: its `plugin` key picks the model.
"""

__all__ = ["AnyStep", "AptStep", "DnfStep", "FlatpakStep", "PacmanStep", "SnapStep", "Step", "StepName"]
