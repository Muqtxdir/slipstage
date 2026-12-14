# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Plugin errors.
"""

from slipstage.errors.base import SlipstageError


class PluginError(SlipstageError):
    """
    A plugin couldn't turn its steps into instructions.
    """
