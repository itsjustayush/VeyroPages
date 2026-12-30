#!/usr/bin/env python3
"""Measure Veyro C99 native (`vey build --native`) & Wasm vs Veyro VM vs CPython.

Writes `benchmarks/native_results.json` from real timed runs on this machine
after verifying byte-identical stdout across VM, native C99, and CPython.
"""

import datetime
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = str(ROOT.parent / "VeyroLang" / "rust" / "target" / "release" / "vey")

NATIVE_CASES = [
    ("01_fizzbuzz", {"N": "200000"}, 5),
    ("02_primes", {"N": "200000"}, 5),
    ("03_sorting", {"N": "12000"}, 5),
    ("04_fibonacci", {"N": "400000"}, 5),
    ("05_matrix", {"N": "80"}, 5),
    ("07_bank", {"N": "30000"}, 5),
    ("08_rps", {"N": "60000"}, 5),
]


def timed(cmd, env_overrides, repeats):
    env = os.environ.copy()
    env.update(env_overrides)
    times = []
    stdout = ""
    for _ in range(repeats):
        t0 = time.perf_counter()
        proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
        dt = (time.perf_counter() - t0) * 1000.0
        if proc.returncode != 0:
            raise SystemExit(f"Failed ({proc.returncode}): {cmd}\n{proc.stderr}")
        stdout = proc.stdout
        times.append(dt)
    return round(statistics.median(times), 2), stdout


def main():
    vey_ver = subprocess.run([CLI, "version"], capture_output=True, text=True).stdout.strip()
    py_ver = subprocess.run([sys.executable, "--version"], capture_output=True, text=True).stdout.strip()
    entries = []
    with tempfile.TemporaryDirectory(prefix="vey-native-bench-") as td:
        for name, env_overrides, repeats in NATIVE_CASES:
            vyr = str(ROOT / "projects" / name / "main.vyr")
            py = str(ROOT / "projects" / name / "python" / "main.py")
            out_bin = str(Path(td) / name)

            t0 = time.perf_counter()
            b = subprocess.run([CLI, "build", "--native", "-o", out_bin, vyr], capture_output=True, text=True)
            build_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            if b.returncode != 0:
                print(f"SKIP {name}: {b.stderr.strip()}")
                entries.append({"project": name, "supported": False, "reason": b.stderr.strip()})
                continue

            nat_ms, nat_out = timed([out_bin], env_overrides, repeats)
            vm_ms, vm_out = timed([CLI, "run", vyr], env_overrides, repeats)
            py_ms, py_out = timed([sys.executable, py], env_overrides, repeats)

            assert nat_out == vm_out == py_out, f"Output mismatch on {name}:\nnat={nat_out!r}\nvm={vm_out!r}\npy={py_out!r}"
            speedup_vs_py = round(py_ms / nat_ms, 2) if nat_ms > 0 else 0.0
            speedup_vs_vm = round(vm_ms / nat_ms, 2) if nat_ms > 0 else 0.0
            entries.append({
                "project": name,
                "supported": True,
                "env": env_overrides,
                "repeats": repeats,
                "build_ms": build_ms,
                "native_ms": nat_ms,
                "vm_ms": vm_ms,
                "python_ms": py_ms,
                "speedup_vs_python": speedup_vs_py,
                "speedup_vs_vm": speedup_vs_vm,
                "output_matched": True,
            })
            print(
                f"{name}: native={nat_ms} ms (build {build_ms} ms), "
                f"vm={vm_ms} ms, python={py_ms} ms, "
                f"{speedup_vs_py}x faster than CPython, {speedup_vs_vm}x faster than VM"
            )

        # Also measure Wasm compile + Node.js execution on a pure Int loop kernel
        wasm_src = Path(td) / "kernel.vyr"
        wasm_out = Path(td) / "kernel.wasm"
        wasm_src.write_text(
            "fn sum_to(n: Int): Int {\n"
            "    var acc = 0\n"
            "    for i in range(1, n + 1) {\n"
            "        acc = acc + i\n"
            "    }\n"
            "    return acc\n"
            "}\n"
        )
        t0 = time.perf_counter()
        wb = subprocess.run([CLI, "build", "--emit-wasm", "-o", str(wasm_out), str(wasm_src)], capture_output=True, text=True)
        wasm_build_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        wasm_info = {"supported": wb.returncode == 0, "build_ms": wasm_build_ms}
        if wb.returncode == 0 and shutil.which("node"):
            wasm_info["bytes"] = wasm_out.stat().st_size
            node_js = (
                f"const fs=require('fs');"
                f"const b=fs.readFileSync({json.dumps(str(wasm_out))});"
                f"WebAssembly.instantiate(b).then(({{instance}})=>{{"
                f"const t=performance.now();"
                f"const r=instance.exports.sum_to(10000000n);"
                f"console.log(JSON.stringify({{result:r.toString(),ms:+(performance.now()-t).toFixed(2)}}));"
                f"}});"
            )
            nr = subprocess.run(["node", "-e", node_js], capture_output=True, text=True)
            if nr.returncode == 0:
                wasm_info.update(json.loads(nr.stdout.strip()))
                print(f"wasm sum_to(10M): {wasm_info['ms']} ms ({wasm_info['bytes']} bytes, build {wasm_build_ms} ms, result={wasm_info['result']})")

    data = {
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "veyro_version": vey_ver,
        "python_version": py_ver,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cpu_count": os.cpu_count(),
        "native_entries": entries,
        "wasm_kernel": wasm_info,
    }
    (ROOT / "benchmarks" / "native_results.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
