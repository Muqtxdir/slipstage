# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Manifest errors, with each problem located by its YAML path.
"""

from collections.abc import Iterable
from pathlib import Path
from typing import override

from pydantic import BaseModel, ConfigDict

from slipstage.errors.base import SlipstageError

type Loc = tuple[str | int, ...]


class Problem(BaseModel):
    """
    A single problem in a manifest and where it is.
    """

    model_config = ConfigDict(frozen=True)

    loc: Loc
    message: str

    @property
    def path(self) -> str:
        """
        The location as a YAML path, such as `build.apps.packages[2]`. Top-level problems use the file name.
        """
        out = ""
        for step in self.loc:
            match step:
                case int():
                    out += f"[{step}]"
                case _ if out:
                    out += f".{step}"
                case _:
                    out = step
        return out or "slipstage.yaml"

    @override
    def __str__(self) -> str:
        return f"{self.path}: {self.message}"


class ManifestError(SlipstageError):
    """
    The manifest is missing or unreadable.
    """


class InvalidManifestError(ManifestError):
    """
    The manifest is invalid. Carries every problem found, not just the first.
    """

    def __init__(self, problems: Iterable[Problem], source: Path | None = None) -> None:
        """
        Store the problems. `source` is the file they came from.
        """
        self.problems = tuple(problems)
        self.source = source
        name = source.name if source else "slipstage.yaml"
        super().__init__(f"invalid {name}:\n  " + "\n  ".join(map(str, self.problems)))
