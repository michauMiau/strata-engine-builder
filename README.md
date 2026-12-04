# Project Maya engine builder (CUDA 13)

Builds the **CUDA 13 engine for mw00/project-maya** in GitHub Actions and
publishes it as release assets, so a machine can run the engine from a zip —
**no CUDA install, no compiler, no build tools on the target PC**.

## What's in the release

The workflow publishes one release per project-maya change (tag `v<project-maya
version>`). Each **model-running engine** gets its own asset, same layout:
engine binary + `BUILD.json` + `lib/` with the CUDA runtime libraries, and the
binary's RUNPATH rewritten to `$ORIGIN/lib`:

| Asset | Engine |
|---|---|
| `maya-linux-x64.zip` | main engine — the runner/driver (GLM path) |
| `maya-ik2-linux-x64.zip` | Inkling 2 |
| `maya-ds4-linux-x64.zip` | DeepSeek |
| `maya-mm3-linux-x64.zip` | MiniMax |
| `maya-hy4-linux-x64.zip` | Hy4-Flash |
| `maya-ling-linux-x64.zip` | Ling 3.2 |

The helper binaries (`maya-glm-helper` and the tests) are not packaged — the
engine assets above are what actually run a model.

## How the workflow behaves

- Runs **daily at 06:00 UTC** and on `workflow_dispatch` (manual "Run
  workflow"), to pick up new project-maya commits.
- Checks `mw00/project-maya` main branch for a new commit since the last build;
  update detection is a `git ls-remote` SHA compare (no API rate limits).
- On an update it installs CUDA 13.4 from NVIDIA wheels into `./cuda-13.4`
  (private toolkit, ~600 MB, no sudo), configures and builds all six engine
  binaries, bundles each with its CUDA runtime libraries, gates the artifacts,
  and publishes the release assets. Nothing is installed system-wide.
- Records the built commit in `.engine-build-state` (committed back to this
  repo), so a stable project-maya branch means a skipped build.

## Use it on your PC

The target PC only needs the zip and an NVIDIA driver — no CUDA install,
no compiler, no environment variables. The `lib/` folder must stay next to the
binary (RUNPATH is `$ORIGIN/lib`):

```bash
unzip maya-linux-x64.zip      # engine binary, BUILD.json, lib/
cd maya-linux-x64
./maya --help                 # engine options (a model is needed for a real run)
./maya generate --pack pack/full   # run the engine; flags are the same as project-maya's maya target
```

The bundled `lib/` must stay next to the binary — that is what makes the
engine find its CUDA runtime without any install.

## Using a prebuilt engine with project-maya

These zips are standalone engines. Two ways to run a model:

1. **Standalone (simplest).** Use `maya`/`maya-hy4`/etc. directly (above).
   No `setup.py`, no `maya.py`, no `maya.sh`, no flags. Needs an NVIDIA
   GPU + driver; this build targets **sm_86 / sm_89 / sm_120** (RTX 30/40/50;
   change `MAYA_ARCHES` in the workflow). `libcudart`/`libcublas` are bundled;
   no CUDA toolkit at runtime.
2. **Through `mw00/project-maya`'s `maya.sh` / `maya.py`.** Not automatic —
   **`maya.py` compiles its own engine** into `build/` and has no "use this
   engine" flag; `--rebuild` forces compiling. Its PC check still requires an
   **installed CUDA toolkit (`nvcc`)**. To force it to use this engine you
   must place `maya*` + `lib/` into `project-maya/build/`, keep `lib/` next
   to the binary, not pass `--rebuild`. **This repo ships `MAYA-BUILD.json`**
   (`src` = `setup.source_hash(setup.ENGINE_SOURCES)` for the exact
   project-maya commit, `archs`=[86,89,120], `targets`, `backend`, `nvcc` /
   `host_compiler`, `llama`, `lib_dirs`, bundled `lib/`→`$ORIGIN/lib`), so
   `maya.py` only skips compiling when `meta["src"]` matches, your GPU arch
   is in `archs` (sm_86/89/120), `target in targets`, and any `--nvcc` /
   `--host-compiler` match. Extract into `project-maya/build/`
   (`build/maya-hy4`, `build/lib`, `build/MAYA-BUILD.json`, `build/BUILD.json`)
   and `maya.py` reports "engine already compiled". `maya-glm-helper` isn't
   packaged (not needed for `maya-hy4`; main `maya` still builds it). See
   `maya.py` `build_step`.

## Setting up hy4-flash (Hy4-Flash)

Model `hy4-flash`, engine `maya-hy4`, model set `peasantsmith/Hy4-Flash-Maya-GGUF`,
auto-downloaded + packed by project-maya. Needs an NVIDIA GPU (Hy4 build: V100 onward).

**Standalone engine asset from this repo:**

```bash
unzip maya-hy4-linux-x64.zip        # `maya-hy4`, lib/, BUILD.json; RUNPATH $ORIGIN/lib
# pack the Hy4-Flash GGUF first with tools/hy4/pack_gguf.py (writes <model>/maya-hy4); feed it that pack:
./maya-hy4 --pack <model>/maya-hy4 (--ids @file [--gen N] | --kld ref.kld)
# `maya-hy4` is NOT main `maya`: no `generate`, no `--serve`, no raw GGUF, no `--help`; `maya.sh`/`maya.py` handle serving
```

**Or let project-maya set up the model + pack** (`mw00/project-maya`, needs CUDA
toolkit; it builds `maya-hy4` unless you point it at the prebuilt above):

```bash
git clone https://github.com/mw00/project-maya
cd project-maya
./maya.sh --model hy4-flash-maya-xs            # downloads + packs Hy4-Flash-Maya-XS, starts dashboard/API
# choose a size:  ./maya.sh --model hy4-flash-maya-xs --hy4-quant <size>
# Tencent's own quant set instead:  ./maya.sh --model hy4-flash-q4_k_m
```

`--model hy4-flash-maya-xs` selects the Maya-XS size of `hy4-flash`; `--hy4-quant`
picks the quant (`maya-xs`/`maya-s`/… + `q4_k_m`; `maya.sh` lists what's uploaded);
no flag `hy4-flash` asks you. Everything after that (context, GPU split, port…)
is `maya.py` as usual.

## Files

- `.github/workflows/build-maya-engine.yml` — the auto-build workflow
- `scripts/install-cuda.sh` — assembles CUDA 13.4 into `./cuda-13.4`
  (no sudo, no `/usr/local`, about 600 MB instead of the 4.3 GB runfile)
- `README.md` — this file

## Notes

- The repo was created to build the Strata engine (the old workflow is gone).
  It now builds the project-maya engine instead; the workflow name, asset names
  and arch set are the values the maintainer chose for their machines, easy to
  adjust in the workflow file.
- Release asset names follow `<engine>-linux-x64.zip`. If the launcher on your
  machine expects a different name, change `ASSET="..."` in the publish step.
