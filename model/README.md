# Compiled Model Artefacts

The **`TwoConnectedTanks`** simulation executable, together with every library
and data file it needs at runtime.

**This directory is self-contained.** The executable runs on a machine with no
OpenModelica installation — verified by clearing `PATH` down to
`C:\WINDOWS\system32` and running it.

## Quick check

From inside this directory:

```bash
NonInteractingTanks.TwoConnectedTanks.exe -startTime=0 -stopTime=3 -stepSize=0.002
```

Expected output:

```
LOG_SUCCESS | info | The initialization finished successfully without homotopy method.
LOG_SUCCESS | info | The simulation finished successfully.
```

Exit code `0`, and a `NonInteractingTanks.TwoConnectedTanks_res.mat` result
file appears (~29 KB). That result file is regenerated on every run and is
deliberately excluded from version control.

## Build environment

| | |
| --- | --- |
| **OpenModelica** | v1.27.0 (64-bit) |
| **Operating system** | Windows 11 |
| **Toolchain** | MinGW-w64 / UCRT64, bundled with OpenModelica |
| **Modelica Standard Library** | 4.1.0 (auto-substituted for the requested 4.0.0) |

## Contents

### Simulation

| File | Purpose |
| --- | --- |
| `NonInteractingTanks.TwoConnectedTanks.exe` | The compiled simulation. |
| `..._init.xml` | Default parameter values. **Required** — the executable will not start without it in the working directory. |
| `..._info.json` | Model metadata. |
| `..._JacA.bin` | Jacobian sparsity pattern. **Required** — the solver aborts with `Could not open sparsity pattern file` without it, despite this looking like build scratch. |
| `..._external_functions.json` | External function manifest (empty for this model). |

### Runtime libraries

20 DLLs copied from `<OpenModelica>/bin`, ~82 MB total. The largest are
`libopenblas.dll` (42 MB) and `libSimulationRuntimeC.dll` (27 MB). System DLLs
from `C:\WINDOWS` are deliberately **not** included — every Windows machine
already has those.

The set was resolved mechanically rather than guessed, via `ldd` from the
OpenModelica MSYS toolchain. See
[`tools/collect_model_artifacts.py`](../tools/collect_model_artifacts.py),
which re-derives and re-copies the whole set:

```bash
python tools/collect_model_artifacts.py --build-dir <build> --model NonInteractingTanks.TwoConnectedTanks
```

### Source

| Path | Contents |
| --- | --- |
| `source/` | The Modelica package that was actually compiled. |
| `source-original/` | The package exactly as distributed by FOSSEE, unmodified. |
| `PATCH.diff` | The single change between the two, with rationale. |

## Important: the distributed model does not run

The package as supplied **cannot be simulated anywhere in the range the task
mandates** (`0 ≤ start < stop < 5`).

`Tank.mo` holds the outflow at zero for the first five seconds:

```modelica
if time <= 5 then
  Qo = 0;
else
  Qo = sqrt(h);
end if;
```

`Tank2.mo` then divides by that same value:

```modelica
Q1 = flowConnect.F;   // == tank1.Qo
T = V/(Q1);           // V = 10
```

Every run in `[0, 5)` therefore terminates at initialisation:

```
LOG_ASSERT | debug | division by zero at time 0, (a=10) / (b=0),
                     where divisor b expression is: tank2.Q1
LOG_ASSERT | info  | simulation terminated by an assertion at initialization
```

Choosing a different start time does not help — the entire mandated interval
lies inside the window where `Qo` is zero. Neither the simulation runtime nor
`omc` exposes a flag to suppress the generated division-by-zero assertion (both
flag lists were searched), so the model itself had to be corrected.

`T` is a residence time, volume ÷ flow, which is genuinely undefined at zero
flow. The guard reports `0` as a sentinel for "no flow" rather than inventing a
physical value:

```modelica
T = if Q1 > 0 then V/Q1 else 0;
```

Nothing else in the model reads `T`, so the tank dynamics are unchanged. Full
rationale in [`PATCH.diff`](PATCH.diff); the untouched original is preserved in
`source-original/` for comparison.

## Rebuilding

With `omc` on `PATH`, from this directory:

```bash
omc build_model.mos
```

That regenerates the executable and its data files in place. If you change
OpenModelica versions, re-run the artefact collector afterwards so the DLLs
match the new build.

### Why `omc` rather than OMEdit

The model was first loaded and built in OMEdit, which is how the division-by-
zero defect below was found. The final build uses `omc` so that it is
reproducible from a script rather than a sequence of GUI steps. OMEdit is a
front end over the same compiler, so the generated code is identical.

The two paths do name their output differently:

| Built via | Executable |
| --- | --- |
| OMEdit | `NonInteractingTanks.TwoConnectedTanks/TwoConnectedTanks.exe` |
| `omc` | `NonInteractingTanks.TwoConnectedTanks.exe` |

OMEdit uses the short model name inside a subdirectory; `omc` uses the fully
qualified name in the working directory. This repository ships the `omc`
naming. If you rebuild through OMEdit instead, point the launcher at the
differently-named binary — the application accepts any OpenModelica simulation
executable, not just this one.

## How the executable is invoked

`-override` does **not** work for the time range. It sets *model variables*,
and `startTime`/`stopTime` are simulation settings, so the runtime rejects
them:

```
warning | simulation_input_xml.c: override variable name not found in model: startTime
```

The correct flags — the ones OMEdit itself uses — are direct:

```bash
-startTime=<int> -stopTime=<int> -stepSize=<float>
```

Passing `-stepSize` is optional but suppresses a warning about the runtime
having to recalculate the integrator step after a time-range override.
