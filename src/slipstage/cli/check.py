# SPDX-License-Identifier: AGPL-3.0-or-later
"""
`slipstage check`: checks the manifest.
"""

from slipstage.cli.utilities import project


def check_command() -> None:
    """
    Check slipstage.yaml without building anything.
    """
    project()


__all__ = ["check_command"]
