# 04 — Fibonacci

Computes Fibonacci numbers two ways: an iterative loop that returns
`fib(n) mod 1_000_000_007`, and a naive recursive `fib(20)`.

## Run

```sh
vey run projects/04_fibonacci/main.vyr
N=100000 vey run projects/04_fibonacci/main.vyr
python3 projects/04_fibonacci/python/main.py
```

`N` comes from the environment (default `10000`).

## What it shows

- Recursive and iterative functions
- Typed numeric arithmetic; `/` is not used here (see 09 for int division)
- Modulo on large-ish integers
- Function calls inside string concatenation

## Files

- `main.vyr` — Veyro version
- `python/main.py` — the same algorithm in Python
- `../../REPORT.md` — benchmark report
