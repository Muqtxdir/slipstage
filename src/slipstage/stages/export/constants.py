# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Export stage constants: the seekable zstd frame size, the read size and the file suffix.
"""

from typing import Final

# Uncompressed size of each frame. The installer decompresses frames independently and in parallel
FRAME_SIZE: Final = 8 << 20

# How much to read from the engine and write to the compressor at a time
CHUNK_SIZE: Final = 1 << 20

SUFFIX: Final = ".raw.zst"
