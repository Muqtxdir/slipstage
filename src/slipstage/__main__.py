# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Starts the slipstage command, or says how to install it when the `cli` extra is missing.
"""

import sys


def run() -> None:
    """
    Run the command. Without the `cli` extra, print how to install it and exit with code 1.
    """
    try:
        from slipstage.cli.main import main  # noqa: PLC0415 - fails without the extra
    except ImportError as exc:
        match exc.name:
            case "slipstage.cli":
                sys.exit(str(exc))
            case _:
                raise
    main()


if __name__ == "__main__":
    run()
