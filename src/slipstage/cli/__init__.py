# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The slipstage command: one module per command, put together in `slipstage.cli.main`. Needs `slipstage[cli]`.
"""

from importlib.util import find_spec

if not all(find_spec(name) for name in ("typer", "rich")):
    msg = "slipstage.cli needs the cli extra: pip install 'slipstage[cli]'"
    raise ImportError(msg, name=__name__)
