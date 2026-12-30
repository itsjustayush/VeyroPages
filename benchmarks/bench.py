#!/usr/bin/env python3
"""VeyroPages benchmark harness: Veyro vs Python, same algorithms, same output.

Usage (from the VeyroPages repository root):
    python3 benchmarks/bench.py

Writes benchmarks/results.json and REPORT.md with the measured numbers.
No number in the report is written by hand.
"""

import datetime
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")

# project directory, environment for the timed run, repeats
CASES = [
    ("01_fizzbuzz", {"N": "200000"}, 5),
    ("02_primes", {"N": "200000"}, 5),
    ("03_sorting", {"N": "12000"}, 5),
    ("04_fibonacci", {"N": "400000"}, 5),
    ("05_matrix", {"N": "80"}, 5),
    ("06_wordcount", {"REPEAT": "40"}, 5),
    ("07_bank", {"N": "30000"}, 5),
    ("08_rps", {"N": "60000"}, 5),
]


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


CLI = find_cli()


def timed(cmd, env_overrides, repeats):
    env = os.environ.copy()
    env.update(env_overrides)
    times = []
    stdout = ""
    stderr = ""
    code = 0
    for _ in range(repeats):
        start = time.perf_counter()
        proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
        elapsed = time.perf_counter() - start
        stdout = proc.stdout
        stderr = proc.stderr
        code = proc.returncode
        if code != 0:
            raise SystemExit(f"Command failed ({code}): {' '.join(map(str, cmd))}\n{stderr}")
        times.append(elapsed * 1000.0)
    return {
        "median_ms": round(statistics.median(times), 2),
        "min_ms": round(min(times), 2),
        "max_ms": round(max(times), 2),
        "all_ms": [round(t, 2) for t in times],
        "stdout": stdout,
        "stderr": stderr,
    }


def main():
    veyro_version = subprocess.run(
        cli_cmd(CLI, "version"), cwd=ROOT, capture_output=True, text=True
    ).stdout.strip()
    native = CLI.suffix != ".ts"
    backend = "native Rust compiler + stack bytecode VM" if native else "TypeScript compiler + tree-walking interpreter on Node"
    py_version = subprocess.run(
        [sys.executable, "--version"], capture_output=True, text=True
    ).stdout.strip() or platform.python_version()

    entries = []
    for name, env_overrides, repeats in CASES:
        project = ROOT / "projects" / name
        veyro_cmd = cli_cmd(CLI, "run", str(project / "main.vyr"))
        python_cmd = [sys.executable, str(project / "python" / "main.py")]

        v = timed(veyro_cmd, env_overrides, repeats)
        p = timed(python_cmd, env_overrides, repeats)
        matched = v["stdout"] == p["stdout"]

        # Veyro type-check time (front end only, process startup included).
        check = timed(cli_cmd(CLI, "check", str(project / "main.vyr"), "--json"), {}, 3)
        checks_ok = json.loads(check["stdout"]).get("ok") is True

        entry = {
            "project": name,
            "env": env_overrides,
            "repeats": repeats,
            "output_matched": matched,
            "veyro": {k: v[k] for k in ("median_ms", "min_ms", "max_ms", "all_ms")},
            "python": {k: p[k] for k in ("median_ms", "min_ms", "max_ms", "all_ms")},
            "ratio": round(v["median_ms"] / p["median_ms"], 2),
            "check_median_ms": check["median_ms"],
            "check_ok": checks_ok,
        }
        entries.append(entry)
        print(
            f"{name}: veyro={entry['veyro']['median_ms']} ms, "
            f"python={entry['python']['median_ms']} ms, ratio={entry['ratio']}x, "
            f"match={matched}"
        )
        if not matched:
            raise SystemExit(f"Output mismatch for {name}:\nVeyro: {v['stdout']!r}\nPython: {p['stdout']!r}")

    # Startup baseline: smallest possible program.
    hello_veyro = timed(cli_cmd(CLI, "run", str(ROOT / "benchmarks" / "hello.vyr")), {}, 5)
    hello_python = timed([sys.executable, "-c", "print('hi')"], {}, 5)

    slower = [e for e in entries if e["ratio"] > 1.0]
    faster = [e for e in entries if e["ratio"] <= 1.0]
    ratios = sorted(e["ratio"] for e in entries)
    median_ratio = statistics.median(ratios)

    result = {
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "veyro_version": veyro_version,
        "python_version": py_version,
        "backend": backend,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cpu_count": os.cpu_count(),
        "veyro_cli": str(CLI),
        "startup": {
            "veyro_hello_median_ms": hello_veyro["median_ms"],
            "python_hello_median_ms": hello_python["median_ms"],
        },
        "summary": {
            "projects": len(entries),
            "veyro_slower": len(slower),
            "veyro_faster_or_equal": len(faster),
            "median_ratio": round(median_ratio, 2),
            "all_outputs_matched": all(e["output_matched"] for e in entries),
            "all_checks_ok": all(e["check_ok"] for e in entries),
        },
        "entries": entries,
    }
    (ROOT / "benchmarks" / "results.json").write_text(json.dumps(result, indent=2) + "\n")

    # ---- REPORT.md ----
    lines = []
    lines.append("# VeyroPages — Honest Performance and Comparison Report\n")
    lines.append(
        "This report is generated by `benchmarks/bench.py` from real runs on this machine. "
        "Every number below comes from `benchmarks/results.json`; nothing is estimated by hand.\n"
    )
    lines.append(f"- Generated (UTC): {result['generated_utc']}")
    lines.append(f"- Veyro: `{result['veyro_version']}` ({backend})")
    lines.append(f"- Python: {result['python_version']} (CPython)")
    lines.append(f"- Machine: {result['platform']} ({result['machine']}), {result['cpu_count']} logical CPU(s)\n")

    lines.append("## Method\n")
    lines.append(
        "Each project runs in Veyro and in Python with the same algorithm, the same inputs "
        "(environment variables shown below), and the same printed output. The harness checks that "
        "stdout matches byte for byte before reporting timings. Each time is the full process wall "
        "time (`subprocess.run`), including interpreter startup, type checking (Veyro) and parsing "
        "(Python). Each case is run N times; the table shows the median. The Veyro front-end "
        "(`vey check --json`) is timed separately so you can see the type-check cost.\n"
    )
    lines.append(
        f"Startup baseline for a program that only prints `hi`: Veyro **{hello_veyro['median_ms']} ms**, "
        f"Python **{hello_python['median_ms']} ms**.\n"
    )

    lines.append("## Results\n")
    lines.append("| Project | Workload env | Repeats | Veyro median (ms) | Python median (ms) | Veyro / Python | Veyro check only (ms) | Output match |")
    lines.append("| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |")
    for e in entries:
        env_text = ", ".join(f"`{k}={v}`" for k, v in e["env"].items())
        lines.append(
            f"| `{e['project']}` | {env_text} | {e['repeats']} | {e['veyro']['median_ms']:.2f} | "
            f"{e['python']['median_ms']:.2f} | {e['ratio']:.2f}× | {e['check_median_ms']:.2f} | "
            f"{'yes' if e['output_matched'] else 'NO'} |"
        )
    lines.append("")
    lines.append(
        f"Summary: Veyro was slower in **{len(slower)} of {len(entries)}** projects and faster or equal in "
        f"**{len(faster)} of {len(entries)}**. The median Veyro/Python time ratio is **{median_ratio:.2f}×** "
        f"(a ratio above 1 means Veyro is slower). All outputs matched: "
        f"**{'yes' if result['summary']['all_outputs_matched'] else 'no'}**. "
        f"All programs passed `vey check`: **{'yes' if result['summary']['all_checks_ok'] else 'no'}**.\n"
    )

    lines.append("## Honest interpretation\n")
    lines.append(
        f"- Veyro v0.3 is a **type checker plus a stack-based bytecode VM written in Rust** "
        f"({backend}). Python is a mature C implementation with decades of optimization, tuned "
        "startup and a large standard library. The table above says exactly where Veyro is "
        "faster or slower and by how much.\n"
        "- A ratio is **not** a claim about the language design. It measures today's backend. "
        "No JIT and no native code generator exist yet in Veyro v0.3; the bytecode VM replaced "
        "the v0.2 tree-walking interpreter.\n"
        "- Veyro pays a fixed startup cost per run (process start plus parse, type check and "
        "bytecode compile). Short scripts are dominated by that cost. `vey check` shows the "
        "parse + type-check part.\n"
        "- Veyro's advantages today are not speed. They are static type checking before execution, "
        "exhaustive `match`, null-safe `Option`/`Result`, traits, runtime-checked `requires`/`ensures` "
        "contracts, and machine-readable `vey describe` / `vey check --json` output for agents. "
        "Python has a much larger standard library, ecosystem and package base. Veyro does not "
        "beat Python or other existing languages overall yet, and this report does not claim that.\n"
    )

    lines.append("## Rattle and Blood — honest status\n")
    lines.append(
        "The project mandate asks Veyro to take inspiration from Rattle (formal verification, "
        "contracts, verified backend) and Blood (memory safety without lifetime annotations, "
        "services, property testing, model checking). Current status in Veyro v0.3:\n"
    )
    lines.append("| Idea | Source | Veyro v0.3 status |")
    lines.append("| --- | --- | --- |")
    lines.append("| `requires` / `ensures` contracts | Rattle | **Implemented at runtime** (checked on every call; violations raise a catchable contract error). Conditions are statically type-checked as `Bool`. |")
    lines.append("| Formal proofs / mathematical verification | Rattle | **Not implemented.** No theorem prover, no proof checker, no verified backend. Runtime contracts are testing, not proof. |")
    lines.append("| Ownership / borrow checking, no GC | Blood | **Not implemented.** v0.3 uses reference-counted managed values inside the VM. A memory model is an open design decision. |")
    lines.append("| Service-based dependencies (`needs:`) | Blood | **Not implemented / planned.** |")
    lines.append("| Property-based and model-checking test tools | Blood | **Not implemented.** Tests are `cargo test` + `node --test` on the compiler plus byte-for-byte cross-language checks in VeyroPages. |")
    lines.append("| Structured concurrency | Blood | **Not implemented.** |")
    lines.append("| AI-native compiler output | Veyro / Rattle-adjacent | **Partly implemented:** `vey describe`, `vey ast`, `vey check --json`, `vey run --json` errors. |")
    lines.append("| Incremental builds | Blood | **Not implemented.** |")
    lines.append("")
    lines.append(
        "So Veyro is **not** yet better than Rattle on assurance or better than Blood on systems "
        "programming. What exists is a working core language with contracts checked at runtime and "
        "an agent-readable compiler interface. The plan to close the gaps is in "
        "`VeyroLang/docs/ASSURANCE.md` and `VeyroLang/docs/ROADMAP.md`.\n"
    )

    lines.append("## What would actually make Veyro faster\n")
    lines.append(
        "1. (Done in v0.3) Compile to bytecode and run a stack VM.\n"
        "2. Add a typed intermediate representation and a native backend (e.g. LLVM or Cranelift) "
        "for compute-heavy programs.\n"
        "3. Inline caches for member lookups and method calls; fewer heap allocations per call.\n"
        "These are engineering work items, not claims. Items 2 and 3 are not implemented in v0.3.\n"
    )

    lines.append("## Reproduce\n")
    lines.append("```sh")
    lines.append("python3 tests/run_tests.py       # checks all outputs match")
    lines.append("python3 benchmarks/bench.py      # regenerates results.json and REPORT.md")
    lines.append("```\n")

    (ROOT / "REPORT.md").write_text("\n".join(lines) + "\n")
    print("wrote benchmarks/results.json and REPORT.md")
    print("startup:", result["startup"])
    print("summary:", result["summary"])


if __name__ == "__main__":
    main()
