# 09 — RPN Calculator

Evaluates a fixed list of reverse Polish notation expressions and prints
either a value or an error message. It exercises the error handling side
of the language.

## Run

```sh
vey run projects/09_rpn/main.vyr
python3 projects/09_rpn/python/main.py
```

## What it shows

- `Result<Int, String>` for recoverable errors
- `match` on strings with a wildcard arm
- `try` / `catch` around `int(tok)` to convert bad input to `Err`
- `int(a / b)` for truncating division (Veyro `/` always returns `Float`)
- A `List<String>` literal with several expressions

## Files

- `main.vyr` — Veyro version
- `python/main.py` — the same logic in Python (with `try` / `except`)
- `../../REPORT.md` — benchmark report
