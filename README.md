# VeyroPages

Real, runnable programs written in **VeyroLang** (`*.vyr`), each documented,
each paired with an equivalent Python program, and checked for identical
output. Benchmarks compare Veyro against CPython on the same algorithms.

This repository is separate from [VeyroLang](https://github.com/itsjustayush/VeyroLang)
(the compiler, type checker, spec and docs).

## Honest headline (read `REPORT.md` for the measured numbers)

- All Veyro programs here type-check with `vey check` and print the **same
  output** as their Python equivalents.
- Veyro v0.4 runs on a **native Rust compiler and optimized stack bytecode VM**
  (`VeyroLang/bin/vey`, zero dependencies). On the latest measured run against
  CPython 3.12.16, Veyro is **faster in 5 of 8** benchmarks and **slower in
  3 of 8**, with a median Veyro/Python ratio of **0.75×** (startup 3.15 ms vs
  27.24 ms). `REPORT.md` shows the exact measured ratio for every project.
- Veyro's strengths include static checks, exhaustive matching,
  `Option` / `Result`, traits, runtime-checked contracts, and machine-readable
  compiler output (`vey check --json`, `vey describe`, `vey lint --json`,
  `vey test --json`) for agents.

## Projects

| # | Project | What it does | Veyro features shown |
| --- | --- | --- | --- |
| 01 | [FizzBuzz](projects/01_fizzbuzz/README.md) | FizzBuzz counters and checksum up to N | loops, `if`, `%`, `str()`, `getenv()` |
| 02 | [Primes](projects/02_primes/README.md) | Sieve of Eratosthenes | `List<Bool>`, indexed assignment, `while` |
| 03 | [Sorting](projects/03_sorting/README.md) | Recursive merge sort | typed recursion, `.slice()`, `.push()` |
| 04 | [Fibonacci](projects/04_fibonacci/README.md) | Iterative (mod) and naive recursive Fibonacci | recursion, modulo, inference |
| 05 | [Matrix](projects/05_matrix/README.md) | N×N integer matrix multiply | `List<List<Int>>`, nested loops |
| 06 | [Word count](projects/06_wordcount/README.md) | Word frequencies from a file | `read_file`, `String` methods, `Map<String, Int>`, sorting lambda |
| 07 | [Bank](projects/07_bank/README.md) | Account simulation | structs, methods, `requires:`/`ensures:`, `Result`, enums, `try`/`catch` |
| 08 | [Rock Paper Scissors](projects/08_rps/README.md) | Deterministic tournament | enums, nested exhaustive `match` |
| 09 | [RPN calculator](projects/09_rpn/README.md) | Stack calculator on fixed expressions | `Result`, string `match`, `try`/`catch`, int division |
| 10 | [Agent inspect](projects/10_agent_inspect/README.md) | Task board + agent tooling demo | traits, impls, contracts, `vey describe` / `vey check --json` |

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
