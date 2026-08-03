"""Console entry point.

Allows the application to be started either as an installed script::

    omlauncher

or as a module::

    python -m omlauncher
"""

from __future__ import annotations

import sys


def main() -> int:
    """Start the Qt application and return its exit code."""
    # Imported lazily so that `python -m omlauncher --help`-style tooling does
    # not pay the cost of loading Qt before it is needed.
    from omlauncher.app import run

    return run(sys.argv)


if __name__ == "__main__":
    sys.exit(main())
