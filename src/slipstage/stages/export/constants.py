# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Export stage constants: the seekable zstd frame size, the read size, and the file's suffix and media type.
"""

from typing import Final

# Uncompressed size of each frame. The installer decompresses frames independently and in parallel
FRAME_SIZE: Final = 8 << 20

# How much to read from the engine and write to the compressor at a time
CHUNK_SIZE: Final = 1 << 20

# Our own, as .snap is for squashfs: the disk is for installing, not for booting as it is
SUFFIX: Final = ".slip"
# What's inside: UAPI.3's media type for disk images, with zstd's suffix
MEDIA_TYPE: Final = "application/vnd.efi.img+zstd"
