#!/usr/bin/env python3
"""End-to-end test of Veyro's Go-style Git package manager (vey add / vey install / import).

Creates a temporary public-style Git repository (`stats_pkg`) with a `veyro.toml`
and `src/lib.vyr`, installs it into a consumer project via `vey add file://...`,
verifies `veyro.lock` has a SHA-256 checksum, runs `vey install`, executes the
consumer program, and prints a check line consumed by `tests/run_tests.py`.
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def find_cli():
    env = os.environ.get("VEYRO_CLI")
    for c in (env, ROOT.parent / "VeyroLang" / "rust" / "target" / "release" / "vey"):
        if c and Path(c).exists():
            return str(c)
    raise SystemExit("Cannot find vey binary")


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"Command failed ({r.returncode}): {cmd}\nstdout: {r.stdout}\nstderr: {r.stderr}")
    return r


def main():
    cli = find_cli()
    with tempfile.TemporaryDirectory(prefix="vey-gitpkg-demo-") as td:
        base = Path(td)
        pkg = base / "stats_pkg"
        app = base / "app"
        (pkg / "src").mkdir(parents=True)
        (app / "src").mkdir(parents=True)

        (pkg / "veyro.toml").write_text('name = "stats_pkg"\nversion = "0.1.0"\nentry = "src/lib.vyr"\n')
        (pkg / "src" / "lib.vyr").write_text(
            "fn sum_list(xs: List<Int>): Int {\n"
            "    var total = 0\n"
            "    for i in range(0, xs.length) {\n"
            "        total = total + xs[i]\n"
            "    }\n"
            "    return total\n"
            "}\n"
        )
        run(["git", "init", "-b", "main"], pkg)
        run(["git", "config", "user.name", "VeyroTest"], pkg)
        run(["git", "config", "user.email", "test@veyro.local"], pkg)
        run(["git", "add", "."], pkg)
        run(["git", "commit", "-m", "initial stats_pkg"], pkg)

        (app / "veyro.toml").write_text('name = "demo_app"\nversion = "0.1.0"\n\n[dependencies]\n')
        (app / "src" / "main.vyr").write_text(
            "import stats_pkg\n"
            "print(\"pkg_sum=\" + str(stats_pkg.sum_list([10, 20, 30, 40])))\n"
        )

        run([cli, "add", f"file://{pkg}"], app)
        lock_text = (app / "veyro.lock").read_text()
        assert 'name = "stats_pkg"' in lock_text, lock_text
        assert "sha256:" in lock_text, lock_text

        run([cli, "install"], app)
        out = run([cli, "run"], app).stdout.strip()
        assert out == "pkg_sum=100", repr(out)

        # Also verify live loopback HTTP multi-route server (web.serve_routes + http.get)
        srv_file = app / "srv.vyr"
        srv_file.write_text(
            "import web\n"
            "let r1: Map<String, Any> = {\"method\": \"GET\", \"path\": \"/hello\", \"status\": 200, \"content_type\": \"application/json\", \"body\": \"{\\\"ok\\\":true}\"}\n"
            "let _ = web.serve_routes(\"127.0.0.1\", 18943, [r1], 1)\n"
        )
        srv = subprocess.Popen([cli, "run", str(srv_file)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            import time, urllib.request
            time.sleep(0.2)
            with urllib.request.urlopen("http://127.0.0.1:18943/hello", timeout=3) as resp:
                body = resp.read().decode()
                assert resp.status == 200 and body == '{"ok":true}', (resp.status, body)
        finally:
            srv.wait(timeout=5)

    print("check ok: True (git add/install/lock/import + web.serve_routes HTTP 200)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
