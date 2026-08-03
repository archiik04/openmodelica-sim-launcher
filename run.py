#!/usr/bin/env python3
"""Convenience launcher for running the app straight from a clone.

The package uses a ``src/`` layout, which normally requires an install step
(``pip install -e .``). This script puts ``src/`` on the import path first, so
a reviewer can clone the repository and simply run::

    python run.py

without installing anything beyond the runtime requirements.
"""

from __future__ import annotations

import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from omlauncher.__main__ import main  # noqa: E402  (path setup must precede import)

if __name__ == "__main__":
    sys.exit(main())
