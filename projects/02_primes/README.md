# 02 — Sieve of Eratosthenes

Counts and sums all primes up to N using a boolean sieve.

## Run

```sh
vey run projects/02_primes/main.vyr
N=100000 vey run projects/02_primes/main.vyr
python3 projects/02_primes/python/main.py
```

`N` comes from the environment (default `10000`).

## What it shows

- `List<Bool>` and indexed assignment `sieve[j] = false`
- `while` loops with nested conditions
- `range(2, n + 1)`

## Files

- `main.vyr` — Veyro version
- `python/main.py` — the same algorithm in Python
- `../../REPORT.md` — benchmark report
