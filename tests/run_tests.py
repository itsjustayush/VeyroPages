#!/usr/bin/env python3
"""Run every VeyroPages program in Veyro and in Python and compare stdout.

Usage (from the VeyroPages repository root):
    python3 tests/run_tests.py

The Veyro CLI is found from VEYRO_CLI, a sibling VeyroLang clone, or the
local workspace layout (../rust/target/release/vey, the native Rust binary).
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")


def find_cli():
    env = os.environ.get("VEYRO_CLI")
    candidates = [
        env,
        ROOT.parent / "VeyroLang" / "rust" / "target" / "release" / "vey",
        ROOT.parent / "rust" / "target" / "release" / "vey",
        ROOT / "VeyroLang" / "rust" / "target" / "release" / "vey",
        ROOT.parent / "VeyroLang" / "compiler" / "src" / "cli.ts",
        ROOT.parent / "compiler" / "src" / "cli.ts",
        ROOT / "VeyroLang" / "compiler" / "src" / "cli.ts",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return Path(c)
    raise SystemExit("Cannot find Veyro CLI. Set VEYRO_CLI to the vey binary (or compiler/src/cli.ts)")


def cli_cmd(cli, *args):
    """Build the command line. Native binaries run directly; .ts needs node."""
    if cli.suffix == ".ts":
        node = shutil.which("node")
        if not node:
            raise SystemExit("node is required to run the TypeScript reference CLI")
        return [node, str(cli), *args]
    return [str(cli), *args]


def run(cmd):
    env = os.environ.copy()
    return subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)


def main():
    cli = find_cli()
    projects = sorted(
        p for p in (ROOT / "projects").iterdir() if p.is_dir() and (p / "main.vyr").exists()
    )
    failures = 0
    total = 0
    for p in projects:
        name = p.name
        total += 1
        py = p / "python" / "main.py"
        veyro = run(cli_cmd(cli, "run", str(p / "main.vyr")))

        if not py.exists():
            ok = veyro.returncode == 0 and veyro.stdout.strip() != ""
            extra = ""
            inspect = p / "inspect.py"
            if inspect.exists():
                ins = run([sys.executable, str(inspect)])
                ok = ok and ins.returncode == 0 and "check ok: True" in ins.stdout
                extra = " (inspect.py ok)" if ins.returncode == 0 else f" (inspect.py failed: {ins.stderr.strip()})"
            print(f"{'PASS' if ok else 'FAIL'} {name}{extra}")
            if not ok:
                failures += 1
                if veyro.returncode != 0:
                    print("  veyro stderr:", veyro.stderr.strip())
            continue

        py_run = run([sys.executable, str(py)])
        same = veyro.stdout == py_run.stdout
        ok = veyro.returncode == 0 and py_run.returncode == 0 and same
        print(f"{'PASS' if ok else 'FAIL'} {name}")
        if not ok:
            failures += 1
            print("  veyro rc:", veyro.returncode, "python rc:", py_run.returncode)
            if veyro.returncode != 0:
                print("  veyro stderr:", veyro.stderr.strip())
            if py_run.returncode != 0:
                print("  python stderr:", py_run.stderr.strip())
            if veyro.stdout != py_run.stdout:
                print("  veyro stdout:", repr(veyro.stdout[:400]))
                print("  python stdout:", repr(py_run.stdout[:400]))

    print(f"\n{total - failures}/{total} projects passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
