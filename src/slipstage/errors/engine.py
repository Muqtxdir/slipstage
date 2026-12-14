# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Container engine errors.
"""

from slipstage.errors.base import SlipstageError


class EngineError(SlipstageError):
    """
    The container engine failed or returned something unexpected.
    """


class EngineUnreachableError(EngineError):
    """
    Nothing answered at the engine endpoint.
    """
