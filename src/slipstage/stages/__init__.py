# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Pipeline stages: check, build, disk, export and push. clean removes what they leave in the engine.

Each stage is a package, with its code in __init__ and its constants in constants.py.
"""
