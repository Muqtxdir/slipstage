# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Push stage constants: the artifact's type and its annotations.
"""

from typing import Final

ARTIFACT_TYPE: Final = "application/vnd.slipstage"

# The spec's annotations start with this
OCI: Final = "org.opencontainers.image"
