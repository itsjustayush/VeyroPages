# 05 — Matrix Multiplication

Builds two N×N integer matrices from a deterministic generator and
multiplies them with the i-k-j loop order. Prints a total checksum and the
diagonal checksum.

## Run

```sh
vey run projects/05_matrix/main.vyr
N=40 vey run projects/05_matrix/main.vyr
python3 projects/05_matrix/python/main.py
```

`N` comes from the environment (default `12`).

## What it shows

- Nested generic types: `List<List<Int>>`
- Returning collections from functions
- Triple nested `for` loops and modulo arithmetic

## Files

- `main.vyr` — Veyro version
- `python/main.py` — the same algorithm in Python
- `../../REPORT.md` — benchmark report
