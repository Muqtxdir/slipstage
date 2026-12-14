# SPDX-License-Identifier: AGPL-3.0-or-later
"""
In-memory tars for the engine's API: build contexts and files copied into containers.
"""

import io
import tarfile
from collections.abc import Mapping


def pack(files: Mapping[str, bytes]) -> bytes:
    """
    Return a tar holding `files`, keyed by path. ustar, because both engines misread tarfile's default format.
    """
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for path, data in files.items():
            info = tarfile.TarInfo(path)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


__all__ = ["pack"]
