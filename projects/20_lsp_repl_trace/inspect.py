#!/usr/bin/env python3
"""Verify Veyro v0.7 developer tooling: REPL, LSP JSON-RPC 2.0, --trace, --strict-pure, shrinking."""

import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLI = os.environ.get("VEYRO_CLI") or str(ROOT.parent / "VeyroLang" / "rust" / "target" / "release" / "vey")


def frame(obj):
    data = json.dumps(obj).encode("utf-8")
    return f"Content-Length: {len(data)}\r\n\r\n".encode("ascii") + data


def main():
    # 1. REPL
    repl = subprocess.run([CLI, "repl"], input="let a = 19\na + 23\n:quit\n", capture_output=True, text=True)
    assert repl.returncode == 0 and "42" in repl.stdout, (repl.stdout, repl.stderr)

    # 2. LSP JSON-RPC 2.0
    lsp_in = (
        frame({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        + frame({"jsonrpc": "2.0", "method": "initialized", "params": {}})
        + frame({
            "jsonrpc": "2.0",
            "method": "textDocument/didOpen",
            "params": {"textDocument": {"uri": "file:///t.vyr", "text": "fn greet(): Int { return 7 }\n"}},
        })
        + frame({
            "jsonrpc": "2.0",
            "id": 2,
            "method": "textDocument/documentSymbol",
            "params": {"textDocument": {"uri": "file:///t.vyr"}},
        })
        + frame({"jsonrpc": "2.0", "id": 3, "method": "shutdown", "params": None})
        + frame({"jsonrpc": "2.0", "method": "exit", "params": None})
    )
    lsp = subprocess.run([CLI, "lsp"], input=lsp_in, capture_output=True)
    assert lsp.returncode == 0, lsp.stderr
    lsp_out = lsp.stdout.decode("utf-8")
    assert '"vey-lsp"' in lsp_out and "publishDiagnostics" in lsp_out and '"name":"greet"' in lsp_out, lsp_out

    # 3. --trace, --strict-pure, and shrinking
    with tempfile.TemporaryDirectory(prefix="vey-v07-dev-") as td:
        pure = Path(td) / "pure.vyr"
        pure.write_text("fn sq(x: Int): Int { return x * x }\n")
        assert subprocess.run([CLI, "check", "--strict-pure", str(pure)], capture_output=True).returncode == 0

        impure = Path(td) / "impure.vyr"
        impure.write_text('fn noisy(): Void { print("hi") }\nnoisy()\n')
        assert subprocess.run([CLI, "check", "--strict-pure", str(impure)], capture_output=True).returncode == 1
        tr = subprocess.run([CLI, "run", "--trace", "--json", str(impure)], capture_output=True, text=True)
        assert tr.returncode == 0 and json.loads(tr.stderr.strip()).get("trace") is True, tr.stderr

        shrink = Path(td) / "shrink.vyr"
        shrink.write_text("import testing\nfn p(x: Int): Bool { return x < 50 }\ntesting.forall_int(200, 0, 1000, p)\n")
        sh = subprocess.run([CLI, "run", str(shrink)], capture_output=True, text=True)
        assert sh.returncode == 1 and "shrunk=50" in sh.stderr, sh.stderr

    print("check ok: True (REPL + LSP JSON-RPC 2.0 + --trace + --strict-pure + shrinking)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
