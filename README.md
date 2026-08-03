# OpenModelica Simulation Launcher

A PyQt6 desktop application for running compiled OpenModelica models over a
user-specified simulation time range — without touching OMEdit or a terminal.

Built as a FOSSEE screening task submission.



---

## What it does

OpenModelica compiles a Modelica model into a standalone executable. That
executable is driven entirely by command-line flags, which makes it awkward to
use interactively — you have to remember the flag syntax, run it from the right
directory, and read the results out of a file afterwards.

This application wraps that executable in a graphical front end. You pick the
simulation binary, choose a start and stop time, press **Run**, and watch the
simulation's output stream into the window as it executes.

## Features

- **Pick any OpenModelica simulation executable** through a file browser, with
  the last-used path remembered between sessions.
- **Integer start / stop time inputs**, validated live against the required
  range `0 ≤ start < stop < 5`. The run button stays disabled until the input
  is valid, and explains why.
- **Non-blocking execution** — the simulation runs in a child process managed
  by Qt, so the interface stays responsive and can be cancelled mid-run.
- **Live console output**, streamed from the simulation as it runs rather than
  dumped at the end.
- **Result plotting** — the tank levels are parsed from the result file and
  charted once the run completes.

## Requirements

- Python 3.9 or newer (developed against 3.11)
- Windows 10/11 or Linux
- The bundled model executable in [`model/`](model/) — or any other
  OpenModelica-generated simulation binary

OpenModelica itself is **not** required to run this application. It is only
needed to compile a model in the first place; the executable and its runtime
libraries are committed to this repository.

## Installation

```bash
git clone https://github.com/<your-username>/openmodelica-sim-launcher.git
cd openmodelica-sim-launcher
python -m venv .venv
```

Activate the virtual environment:

```bash
.venv\Scripts\activate
```

On Linux or macOS use `source .venv/bin/activate` instead.

Then install the dependencies:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python run.py
```

1. **Application to launch** — browse to `model/TwoConnectedTanks.exe`.
2. **Start time** — an integer, `0` or greater.
3. **Stop time** — an integer, greater than the start time and less than `5`.
4. Press **Run Simulation**.

The application invokes the executable as:

```bash
TwoConnectedTanks.exe -override=startTime=<start>,stopTime=<stop>
```

## How it works

The simulation binary is launched through Qt's `QProcess` rather than Python's
`subprocess`. This matters: `subprocess.run()` blocks the Qt event loop, which
freezes the window for the duration of the run. `QProcess` integrates with the
event loop instead, which is what makes live output streaming and mid-run
cancellation possible.

The working directory of the child process is set to the folder containing the
executable, because OpenModelica binaries read their default parameters from a
`<model>_init.xml` file resolved relative to the current directory.

## Project structure

```
openmodelica-sim-launcher/
├── run.py                      Entry point for running from a clone
├── model/                      Compiled model + runtime libraries
├── src/omlauncher/
│   ├── config.py               All constants in one place
│   ├── app.py                  QApplication bootstrap
│   ├── models/                 Plain dataclasses (no Qt imports)
│   ├── core/                   Validation, process execution, result parsing
│   ├── ui/                     Main window and composed widgets
│   └── utils/                  Logging and platform helpers
└── tests/                      Unit tests for the Qt-free logic
```

The layering is deliberate: everything under `models/` and most of `core/` is
free of Qt imports, so the validation rules and result parsing can be unit
tested without constructing a `QApplication`.

## Development

Install the development dependencies:

```bash
pip install -r requirements-dev.txt
```

Run the test suite:

```bash
pytest
```

Lint and format (PEP 8 via `ruff`):

```bash
ruff check . && ruff format --check .
```

## Building the model yourself

See [`model/README.md`](model/README.md) for the OpenModelica version, build
steps, and the list of runtime libraries the executable depends on.

## License

[MIT](LICENSE)
