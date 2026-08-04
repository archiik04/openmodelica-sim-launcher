"""Application-wide constants.

Every tunable value lives here rather than being scattered through the UI and
process-handling code, so behaviour can be adjusted in one place.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

# ---------------------------------------------------------------------------
# Application identity
# ---------------------------------------------------------------------------
APP_NAME: Final[str] = "OpenModelica Simulation Launcher"
ORG_NAME: Final[str] = "FOSSEE"
VERSION: Final[str] = "0.1.0"

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
# config.py lives at <root>/src/omlauncher/config.py
PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
MODEL_DIR: Final[Path] = PROJECT_ROOT / "model"

# ---------------------------------------------------------------------------
# Simulation time bounds
#
# The screening task mandates:  0 <= start time < stop time < 5
# Both values are integers, so the largest legal stop time is 4.
# ---------------------------------------------------------------------------
MIN_START_TIME: Final[int] = 0
STOP_TIME_LIMIT_EXCLUSIVE: Final[int] = 5
MAX_STOP_TIME: Final[int] = STOP_TIME_LIMIT_EXCLUSIVE - 1

DEFAULT_START_TIME: Final[int] = 0
DEFAULT_STOP_TIME: Final[int] = 3

# ---------------------------------------------------------------------------
# OpenModelica simulation flags
#
# Verified empirically against the bundled OpenModelica 1.27.0 build.
#
# Note that -override does NOT work for the time range. It sets *model
# variables*, and startTime/stopTime are simulation settings rather than
# variables, so the runtime rejects them:
#
#     warning | override variable name not found in model: startTime
#
# The direct flags below are what OMEdit itself passes.
# ---------------------------------------------------------------------------
START_TIME_FLAG: Final[str] = "-startTime"
STOP_TIME_FLAG: Final[str] = "-stopTime"
STEP_SIZE_FLAG: Final[str] = "-stepSize"
RESULT_FILE_FLAG: Final[str] = "-r"

# Overriding the time range without also setting a step size makes the runtime
# recalculate one and emit a warning. Passing it explicitly keeps the log clean.
DEFAULT_STEP_SIZE: Final[float] = 0.002

# ---------------------------------------------------------------------------
# QSettings keys (used to remember the user's last selection)
# ---------------------------------------------------------------------------
SETTINGS_LAST_EXECUTABLE: Final[str] = "last_executable_path"

# ---------------------------------------------------------------------------
# Process handling
# ---------------------------------------------------------------------------
# Hard ceiling on a single simulation run, in milliseconds. The task caps the
# stop time at 5 simulated seconds, so anything past this is a hung process.
SIMULATION_TIMEOUT_MS: Final[int] = 120_000
