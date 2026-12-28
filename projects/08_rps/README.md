# 08 — Rock, Paper, Scissors

A deterministic tournament: player A cycles Rock, Paper, Scissors; player
B uses a small linear congruential generator. The program counts wins,
losses and draws.

## Run

```sh
vey run projects/08_rps/main.vyr
N=20000 vey run projects/08_rps/main.vyr
python3 projects/08_rps/python/main.py
```

`N` comes from the environment (default `300`).

## What it shows

- Unit enums `Move` and `Outcome`
- Nested `match` with exhaustive enum coverage
- Enum equality and returning enums from functions
- Statements as `match` arms

## Files

- `main.vyr` — Veyro version
- `python/main.py` — the same logic in Python with `enum.Enum` and `match`
- `../../REPORT.md` — benchmark report
