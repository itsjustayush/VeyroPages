# 07 — Bank Account Simulation

A deterministic simulation of deposits and withdrawals. It shows how
Veyro combines structs, methods, contracts, `Result`, enums, `match` and
`try` / `catch`.

The account methods carry runtime-checked contracts:

- `deposit` requires `amount > 0` and ensures the new balance equals `result`
- `withdraw` requires `amount > 0` and ensures a successful result is non-negative

A transaction with `amount == 0` breaks a `requires` clause. Veyro raises a
contract error, and the simulation catches it and counts it.

## Run

```sh
vey run projects/07_bank/main.vyr
N=3000 vey run projects/07_bank/main.vyr
python3 projects/07_bank/python/main.py
```

`N` comes from the environment (default `200`).

## What it shows

- `struct` with mutable fields and methods (`self`)
- `requires:` and `ensures:` contracts, including `match` inside `ensures`
- `Result<Int, String>` with `Ok` / `Err` and exhaustive `match`
- `enum Transaction` with payloads
- `try` / `catch` around a contract failure
- Built-in `Error` and thrown values (caught as their value or message)

## Files

- `main.vyr` — Veyro version
- `python/main.py` — the same simulation in Python (raises on contract failure)
- `../../REPORT.md` — benchmark report
