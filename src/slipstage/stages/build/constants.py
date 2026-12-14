# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Build stage constants.
"""

from typing import Final

# Prefix for system image names. localhost/ is never looked up on a registry, so a missing image fails
# instead of pulling someone else's image from Docker Hub
REPOSITORY: Final = "localhost/slipstage"
