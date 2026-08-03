# Compiled Model Artefacts

This directory holds the **`TwoConnectedTanks`** simulation executable produced by
OpenModelica, together with every library it needs at runtime.

> **Status: not yet populated.** Filled in during Phase 1 (model compilation).

## Contents

| File | Purpose |
| --- | --- |
| `TwoConnectedTanks.exe` | The compiled simulation. |
| `TwoConnectedTanks_init.xml` | Default parameter values. **Required** — the executable will not start without it in the working directory. |
| `TwoConnectedTanks_info.json` | Model metadata emitted by the compiler. |
| `*.dll` | Runtime libraries copied from the OpenModelica installation. |

## Build environment

<!-- Fill in during Phase 1. -->

- **OpenModelica version:** _TBD_
- **Operating system:** _TBD_
- **Compiler / toolchain:** _TBD_
- **Build date:** _TBD_

## How this was built

<!-- Fill in during Phase 1. -->

1. Loaded the model package in OMEdit.
2. Set the working directory via **Tools → Options → General**.
3. Built the `TwoConnectedTanks` model.
4. Copied the executable and its dependencies into this directory.

## Verifying it runs standalone

The executable must work on a machine that does **not** have OpenModelica
installed. From inside this directory:

```bash
TwoConnectedTanks.exe -override=startTime=0,stopTime=3
```

A successful run writes a result file (`TwoConnectedTanks_res.mat`) alongside the
executable.

To list the exact set of libraries the executable links against, run the
following from the OpenModelica MSYS shell:

```bash
ldd TwoConnectedTanks.exe
```

Every non-system entry it reports must be present in this directory.
