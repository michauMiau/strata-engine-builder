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
./maya --pack pack/full       # run the engine; flags are the same as project-maya's maya target
```

The bundled `lib/` must stay next to the binary — that is what makes the
engine find its CUDA runtime without any install.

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
