#!/usr/bin/env python3
"""Verify native C99 compilation & byte-identical output on 01-05, 07_bank, 08_rps, and 09_rpn."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLI = os.environ.get("VEYRO_CLI") or str(ROOT.parent / "VeyroLang" / "rust" / "target" / "release" / "vey")
TARGETS = ["01_fizzbuzz", "02_primes", "03_sorting", "04_fibonacci", "05_matrix", "07_bank", "08_rps", "09_rpn"]


def main():
    with tempfile.TemporaryDirectory(prefix="vey-nat-suite-") as td:
        for name in TARGETS:
            vyr = str(ROOT / "projects" / name / "main.vyr")
            py = str(ROOT / "projects" / name / "python" / "main.py")
            out_bin = str(Path(td) / name)
            b = subprocess.run([CLI, "build", "--native", "-o", out_bin, vyr], capture_output=True, text=True)
            assert b.returncode == 0, f"build failed for {name}: {b.stderr}"
            nat = subprocess.run([out_bin], cwd=ROOT, capture_output=True, text=True)
            pyr = subprocess.run([sys.executable, py], cwd=ROOT, capture_output=True, text=True)
            assert nat.returncode == 0 and pyr.returncode == 0, f"run failed for {name}: nat={nat.stderr} py={pyr.stderr}"
            assert nat.stdout == pyr.stdout, f"mismatch for {name}:\nnat={nat.stdout!r}\npy={pyr.stdout!r}"
    print(f"check ok: True ({len(TARGETS)}/{len(TARGETS)} native C99 programs matched Python byte-for-byte)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
