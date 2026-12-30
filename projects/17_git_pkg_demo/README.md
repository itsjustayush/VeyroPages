# 17 — Go-Style Git Package Manager & Live HTTP Server Check

`inspect.py` runs an end-to-end verification of:
1. Creating a local Git package repo (`stats_pkg`) with `veyro.toml` and `src/lib.vyr`.
2. Installing it via `vey add file://...` (Go-style git URL import).
3. Verifying `veyro.lock` records the package name and SHA-256 checksum.
4. Running `vey install` and `vey run` where `import stats_pkg` resolves from `.veyro/pkg/stats_pkg`.
5. Serving a real HTTP/1.1 JSON response via `web.serve_routes` over loopback TCP and fetching it with `urllib.request`.
