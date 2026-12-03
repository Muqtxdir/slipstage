# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Every error the SDK raises, rooted at `SlipstageError`. Front ends decide how they look and the exit code.
"""

from collections.abc import Iterable
from pathlib import Path
from typing import override

from pydantic import BaseModel, ConfigDict

type Loc = tuple[str | int, ...]


class Problem(BaseModel):
    """
    One thing wrong in a manifest, at a location in the document.
    """

    model_config = ConfigDict(frozen=True)

    loc: Loc
    message: str

    @property
    def path(self) -> str:
        """
        The location as YAML paths read: `build.apps.packages[2]`, or the file itself for the top level.
        """
        out = ""
        for step in self.loc:
            out += f"[{step}]" if isinstance(step, int) else f".{step}" if out else step
        return out or "slipstage.yaml"

    @override
    def __str__(self) -> str:
        return f"{self.path}: {self.message}"


class SlipstageError(Exception):
    """
    The root of every error slipstage raises.
    """


class ManifestError(SlipstageError):
    """
    The manifest can't be found or read.
    """


class InvalidManifestError(ManifestError):
    """
    The manifest is there but wrong: carries every problem, not just the first.
    """

    def __init__(self, problems: Iterable[Problem], source: Path | None = None) -> None:
        """
        Collect the problems; `source` names the file they're in.
        """
        self.problems = tuple(problems)
        self.source = source
        name = source.name if source else "slipstage.yaml"
        super().__init__(f"invalid {name}:\n  " + "\n  ".join(map(str, self.problems)))


class PluginError(SlipstageError):
    """
    A plugin can't turn its steps into instructions.
    """


class EngineError(SlipstageError):
    """
    The container engine failed or misbehaved.
    """


class EngineUnreachableError(EngineError):
    """
    No container engine answers at the endpoint.
    """


class EngineCapabilityMissingError(EngineError):
    """
    The engine lacks something a build needs, such as image mounts.
    """


class BuildError(SlipstageError):
    """
    Building the system image failed.
    """


class DiskError(SlipstageError):
    """
    Writing the disk image failed.
    """


class ExportError(SlipstageError):
    """
    Exporting or compressing the disk image failed.
    """


class BootCheckError(SlipstageError):
    """
    The disk image didn't boot to a login prompt.
    """


class PushError(SlipstageError):
    """
    Publishing the artifact failed.
    """
