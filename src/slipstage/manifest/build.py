# SPDX-License-Identifier: AGPL-3.0-or-later
"""
`build`: the named steps.
"""

from slipstage.manifest.steps import AnyStep, StepName

type Build = dict[StepName, AnyStep]
"""
Named steps, in document order: a plugin's steps run in it.
"""
