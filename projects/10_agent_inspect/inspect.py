#!/usr/bin/env python3
"""Agent-native tooling demo for VeyroPages 10.

Runs the Veyro CLI in machine-readable mode, then prints a compact report
that an AI coding agent could use: program structure, contracts, and
diagnostics.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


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


def vey(*args):
    return subprocess.run(
        cli_cmd(find_cli(), *args),
        cwd=HERE,
        capture_output=True,
        text=True,
    )


def main():
    main_file = str(HERE / "main.vyr")
    described = vey("describe", main_file)
    if described.returncode != 0:
        print("describe failed:", described.stderr, file=sys.stderr)
        return 1
    data = json.loads(described.stdout)

    checked = vey("check", main_file, "--json")
    check_data = json.loads(checked.stdout or checked.stderr)

    print("Veyro agent inspection report")
    print(f"  file: {data['file']} ({data['lines']} lines)")
    print(f"  check ok: {check_data['ok']}")
    print("  functions:")
    for fn in data["functions"]:
        contracts = fn["contracts"]
        print(
            f"    - {fn['name']}({', '.join(p['type'] for p in fn['params'])})"
            f" -> {fn['returns']}"
            f"  [requires={contracts['requires']}, ensures={contracts['ensures']}]"
        )
    print("  structs:")
    for s in data["structs"]:
        fields = ", ".join(f"{f['name']}: {f['type']}" for f in s["fields"])
        methods = ", ".join(m["name"] for m in s["methods"])
        print(f"    - {s['name']}({fields})  methods: {methods}")
    print("  enums:")
    for e in data["enums"]:
        print(f"    - {e['name']}: {', '.join(v['name'] for v in e['variants'])}")
    print("  traits:")
    for t in data["traits"]:
        print(f"    - {t['name']}: {', '.join(m['name'] for m in t['methods'])}")
    print("  impls:")
    for i in data["impls"]:
        print(f"    - {i['trait']} for {i['target']}: {', '.join(i['methods'])}")

    # Show that the compiler also gives a structured error for a bad program.
    bad = vey("check", str(HERE / "badsyntax.vyr"), "--json")
    if bad.returncode != 0:
        diag = json.loads(bad.stderr)
        d = diag["diagnostics"][0]
        print(
            f"  sample diagnostic: {d['phase']} error at line {d['line']}: {d['message']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
