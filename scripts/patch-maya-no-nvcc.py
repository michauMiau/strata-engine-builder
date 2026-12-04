#!/usr/bin/env python3
"""Patch a mw00/project-maya checkout so `maya.py` no longer requires an installed CUDA toolkit (nvcc).

`maya.py` `check_pc` unconditionally fails when `find_nvcc()` returns None, even when a prebuilt
engine (e.g. maya-hy4 + matching MAYA-BUILD.json from maya-engine-builder) makes it skip compiling.
This removes ONLY that `nvcc is None` blocker (`problems.append`); nvcc version/`nv--version` checks
still apply when an nvcc IS present. A backup `maya.py.bak` is written.

ONLY SAFE with a prebuilt engine already in `build/` (e.g. `build/maya-hy4` + `MAYA-BUILD.json` with
matching `src`, `archs`, `targets`) so `maya.py`'s `build_step` skips `compile_engine`. With no
prebuilt engine and no CUDA toolkit, `check_pc` would pass and `compile_engine`/cmake would then
fail anyway; my engine does not ship `nvcc`. `maya.py` still needs an NVIDIA GPU + driver + CUDA
runtime libs (the engine bundles its own in `lib/`).

Usage: python3 patch-maya-no-nvcc.py [/path/to/project-maya]
Path is optional and defaults to `.`: copy this script into a project-maya checkout and run it there with no argument.
"""
import shutil
import sys
from pathlib import Path

NEEDLE = 'problems.append((f"the CUDA toolkit (nvcc) is not installed; these GPUs need {want}", toolkit_hint(archs)))'
MARK = 'pass  # patched: prebuilt engine; no CUDA toolkit (nvcc) required'


def main() -> int:
    if len(sys.argv) > 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1] if len(sys.argv) == 2 else ".").expanduser().resolve()
    f = root / "maya.py"
    if not f.is_file():
        sys.exit(f"not a project-maya checkout: {f} missing")
    src = f.read_text(encoding="utf-8")
    if MARK in src:
        print("already patched")
        return 0
    if NEEDLE not in src:
        sys.exit("pattern not found (project-maya version differs); not patched")
    shutil.copy2(f, f.with_suffix(f.suffix + ".bak"))
    f.write_text(src.replace(NEEDLE, MARK, 1), encoding="utf-8")
    print(f"patched {f} (backup {f}.bak)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
