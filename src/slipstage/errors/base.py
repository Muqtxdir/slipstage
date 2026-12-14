# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The base class for slipstage errors.
"""


class SlipstageError(Exception):
    """
    Base class for every error slipstage raises, so front ends can catch them together.
    """
