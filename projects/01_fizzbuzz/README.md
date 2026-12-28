# 01 — FizzBuzz

Classic FizzBuzz from 1 to N. The program is reduced to counters and a
checksum, so small and large runs print the same shape of output.

## Run

```sh
vey run projects/01_fizzbuzz/main.vyr
N=50000 vey run projects/01_fizzbuzz/main.vyr
python3 projects/01_fizzbuzz/python/main.py
```

Set `N` in the environment (default `100`). Run commands from the
VeyroPages repository root.

## What it shows

- `let` and `var` bindings with inferred types
- `for ... in range(start, end)`
- `if`, `%`, `&&`, `!`
- `str()` and `getenv()`

## Files

- `main.vyr` — Veyro version
- `python/main.py` — the same algorithm in Python
- `../../REPORT.md` — benchmark report
