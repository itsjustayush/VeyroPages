# 03 — Merge Sort

Sorts N pseudo-random integers (a small linear congruential generator)
with a recursive merge sort, then checks the result and prints a checksum.

## Run

```sh
vey run projects/03_sorting/main.vyr
N=3000 vey run projects/03_sorting/main.vyr
python3 projects/03_sorting/python/main.py
```

`N` comes from the environment (default `200`).

## What it shows

- Recursive functions with typed `List<Int>` parameters and results
- `if` / `else`, `while`, `break`-free loops
- `.slice()`, `.push()`, `.length`
- `Bool` inference and `&&`

## Files

- `main.vyr` — Veyro version
- `python/main.py` — the same algorithm in Python
- `../../REPORT.md` — benchmark report
