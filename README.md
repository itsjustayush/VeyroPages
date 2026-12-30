# VeyroPages

Real, runnable programs written in **VeyroLang** (`*.vyr`), each documented,
each paired with an equivalent Python program, and checked for identical
output. Benchmarks compare Veyro against CPython on the same algorithms.

This repository is separate from [VeyroLang](https://github.com/itsjustayush/VeyroLang)
(the compiler, type checker, spec and docs).

## Honest headline (read `REPORT.md` for the measured numbers)

- **21/21** Veyro programs here type-check with `vey check` and pass byte-identical
  output checks against their Python twins (or end-to-end `inspect.py` checks).
- Veyro v0.7 runs on a **native Rust compiler and optimized stack bytecode VM**
  (`VeyroLang/bin/vey`, zero dependencies), plus a **C99 native backend**
  (`vey build --native`) and a **WebAssembly (`.wasm`) emitter**
  (`vey build --emit-wasm`).
  - On the **optimized VM** (`benchmarks/bench.py` vs CPython 3.12.16): faster or
    equal in **7 of 8** benchmarks, median ratio **0.78×** (startup **3.61 ms** vs
    **26.33 ms**).
  - On the **C99 native backend** (`benchmarks/native_bench.py`): **8.97×–50.14×
    faster than CPython** across **7/8** timed benchmarks (`01`–`05`, `07_bank`,
    `08_rps`), plus `09_rpn` verified byte-identical (**8/8** native programs).
  - On the **WebAssembly emitter**: `sum_to(10M)` compiles in **3.89 ms** to
    **90 bytes** and runs in **29.89 ms** inside Node.js v22.

## Projects

| # | Project | What it does | Veyro features shown |
| --- | --- | --- | --- |
| 01 | [FizzBuzz](projects/01_fizzbuzz/README.md) | FizzBuzz counters and checksum up to N | loops, `if`, `%`, `str()`, `getenv()`, C99 native |
| 02 | [Primes](projects/02_primes/README.md) | Sieve of Eratosthenes | `List<Bool>`, indexed assignment, `while`, C99 native |
| 03 | [Sorting](projects/03_sorting/README.md) | Recursive merge sort | typed recursion, `.slice()`, `.push()`, C99 native |
| 04 | [Fibonacci](projects/04_fibonacci/README.md) | Iterative (mod) and naive recursive Fibonacci | recursion, modulo, inference, C99 native |
| 05 | [Matrix](projects/05_matrix/README.md) | N×N integer matrix multiply | `List<List<Int>>`, nested loops, C99 native |
| 06 | [Word count](projects/06_wordcount/README.md) | Word frequencies from a file | `read_file`, `String` methods, `Map<String, Int>`, sorting lambda |
| 07 | [Bank](projects/07_bank/README.md) | Account simulation | structs, methods, contracts, `Result`, payload enums, `try`/`catch`, C99 native |
| 08 | [Rock Paper Scissors](projects/08_rps/README.md) | Deterministic tournament | enums, nested exhaustive `match`, C99 native |
| 09 | [RPN calculator](projects/09_rpn/README.md) | Stack calculator on fixed expressions | `Result`, string `match`, `try`/`catch`, C99 native |
| 10 | [Agent inspect](projects/10_agent_inspect/README.md) | Task board + agent tooling demo | traits, impls, contracts, `vey describe` / `vey check --json` |
| 11 | [Stdlib suite](projects/11_stdlib_suite/README.md) | Core stdlib exercise | `math`, `strings`, `path`, `regex`, `datetime`, `collections`, `json` |
| 12 | [Data & CSV](projects/12_data_csv/README.md) | RFC-4180 CSV + tabular stats | `csv.parse_records`, `csv.stringify`, `data.*` |
| 13 | [Web & API](projects/13_web_api/README.md) | HTML/JSON/URL/router helpers | `web.escape_html`, `html_doc`, `json_response`, `router_match`, `http.parse_url` |
| 14 | [Encoding & Store](projects/14_encoding_store/README.md) | Encodings, TOML, JSON store & SQLite3 | `encoding` (hex/base64/SHA-256), `toml.parse`, `db.*` + `sqlite3` CLI bridge |
| 15 | [VUPI Python](projects/15_vupi_python/README.md) | Python bridge prototype | `vupi.available`, `python_version`, `has_package`, `call` |
| 16 | [Testing & Props](projects/16_testing_props/README.md) | Assertions & property checking | `testing.assert_*`, `approx_eq`, deterministic `forall_int` (300 trials) |
| 17 | [Git pkg & Live HTTP](projects/17_git_pkg_demo/README.md) | Go-style Git packages + live HTTP server | `vey add`, `vey install`, SHA-256 `veyro.lock`, `import`, `web.serve_routes` |
| 18 | [v0.7 Stdlib suite](projects/18_stdlib_v07/README.md) | Extended platform modules | `bytes`, `set`, `yaml`, `xml`, `template`, `cache`, `queue`, `events`, `adb`, `crypto_cli` |
| 19 | [Multi-runtime VUPI & Tasks](projects/19_vupi_multi_tasks/README.md) | Python + JS/Node + OS-thread isolates | `vupi.call`, `vupi.call_js`, `vupi.has_runtime`, `tasks.parallel_eval` |
| 20 | [LSP, REPL, Trace & Shrinking](projects/20_lsp_repl_trace/README.md) | Dev/AI tooling check | `vey repl`, `vey lsp` (JSON-RPC 2.0), `--trace`, `--strict-pure`, shrinking |
| 21 | [Native C99 full suite](projects/21_native_full_suite/README.md) | 8/8 native C99 verification | `01`–`05`, `07_bank`, `08_rps`, `09_rpn` byte-identical vs Python |

## Run

You need Rust (stable, `cargo`) to build the native `vey` binary and Python
3.10+ for the comparisons. (Node.js 24+ is only needed for the legacy v0.2
TypeScript reference compiler.) Clone the two repositories side by side:

```sh
git clone https://github.com/itsjustayush/VeyroLang.git
git clone https://github.com/itsjustayush/VeyroPages.git
cd VeyroPages
```

If the compiler is not at `../VeyroLang`, point `VEYRO_CLI` at
`VeyroLang/bin/vey` or `VeyroLang/rust/target/release/vey`.

```sh
# Run a program
../VeyroLang/bin/vey run projects/01_fizzbuzz/main.vyr
# or, if the `vey` launcher is linked/on PATH
vey run projects/01_fizzbuzz/main.vyr

# Compare every Veyro program against Python (stdout must match)
python3 tests/run_tests.py

# Re-run benchmarks and regenerate REPORT.md + benchmarks/results.json
python3 benchmarks/bench.py
```

Some programs read environment variables (`N`, `REPEAT`, `DATA`); each
project README lists them. Run commands from the repository root.

## Repository layout

```text
projects/NN_name/
    main.vyr        Veyro program
    python/main.py  same algorithm in Python
    README.md       documentation for the program
    10_agent_inspect/inspect.py  agent-style report using `vey describe`
benchmarks/
    bench.py        benchmark harness (Veyro vs Python)
    results.json    raw measured results (generated)
    hello.vyr       startup baseline
tests/
    run_tests.py    cross-language output comparison
REPORT.md           honest generated report (numbers, limits, Rattle/Blood status)
```

## Rules this repo follows

1. No fabricated numbers. `REPORT.md` is generated from real runs.
2. A passing test is not a proof. Contracts and tests are explained as what
   they are.
3. Veyro is not claimed to be better than existing languages overall. The
   report states where it loses and what still has to be built.
4. Every Veyro program has a Python twin with the same output, so behaviour
   differences show up as test failures.

## License

MIT (see `LICENSE`).
