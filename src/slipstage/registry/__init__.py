# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Pushing the disk to an OCI registry.
"""

from slipstage.registry.client import Client
from slipstage.registry.constants import EMPTY_CONFIG_DATA
from slipstage.registry.content import EMPTY_CONFIG, Descriptor, Digest, Manifest
from slipstage.registry.reference import Repository, Tag

__all__ = ["EMPTY_CONFIG", "EMPTY_CONFIG_DATA", "Client", "Descriptor", "Digest", "Manifest", "Repository", "Tag"]
