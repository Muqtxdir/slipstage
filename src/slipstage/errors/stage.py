# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Errors for the pipeline stages that run in an engine.
"""

from slipstage.errors.base import SlipstageError


class BuildError(SlipstageError):
    """
    Building the system image failed. `step` names the failing step, such as `build.tools`, when known.
    """

    def __init__(self, message: str, step: str | None = None) -> None:
        """
        Prefix the message with the step name, if there is one.
        """
        super().__init__(f"{step}: {message}" if step else message)
        self.step = step


class DiskError(SlipstageError):
    """
    Writing the disk image failed.
    """


class ExportError(SlipstageError):
    """
    Exporting or compressing the disk image failed.
    """
