# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Errors raised by the SDK, all derived from `SlipstageError`. Front ends decide how to show them and the exit code.
"""

from slipstage.errors.base import SlipstageError
from slipstage.errors.engine import EngineError, EngineUnreachableError
from slipstage.errors.manifest import InvalidManifestError, Loc, ManifestError, Problem
from slipstage.errors.registry import RegistryError, RegistryUnavailableError
from slipstage.errors.stage import BuildError, DiskError, ExportError, PushError

__all__ = [
    "BuildError",
    "DiskError",
    "EngineError",
    "EngineUnreachableError",
    "ExportError",
    "InvalidManifestError",
    "Loc",
    "ManifestError",
    "Problem",
    "PushError",
    "RegistryError",
    "RegistryUnavailableError",
    "SlipstageError",
]
