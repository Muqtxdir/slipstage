# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Disk stage constants: paths inside the tools container and the values that make disks reproducible.
"""

from typing import Final

# The system image, mounted read-only. repart/*.conf copy from here
ROOT: Final = "/run/slipstage/root"
# Where repart/*.conf are copied before the container starts
DEFINITIONS: Final = "/run/slipstage/repart.d"
# The run's volume and the disk file in it
OUT: Final = "/run/slipstage/out"
DISK: Final = "disk.raw"

# Marks containers and volumes with their manifest's slug, so clean can find them
LABEL: Final = "slipstage"

# repart derives every id from this seed, so builds are reproducible. The installer gives each machine its own
SEED: Final = "8b4a4f3e-4f53-4b36-9c3c-1d1a3d0f2a01"

# File times on the ESP. FAT counts years from 1980 in 7 bits, so 0 (1970) wrapped around to 2098
SOURCE_DATE_EPOCH: Final = "315532800"
