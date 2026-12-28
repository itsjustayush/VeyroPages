# 10 — Agent Inspection Demo

A small task board written in VeyroLang, plus a Python script that uses
the compiler's machine-readable output. This shows the AI-native side of
Veyro: an agent can ask the compiler for structure and diagnostics instead
of reading raw source text.

## Run

```sh
vey run projects/10_agent_inspect/main.vyr
python3 projects/10_agent_inspect/inspect.py
```

`inspect.py` looks for the Veyro CLI in `VEYRO_CLI` or in a sibling
`VeyroLang` clone. Locally it also finds `../compiler/src/cli.ts`.

## What it shows

- Structs with methods, a trait with an `impl`, and `match` on `Bool`
- Contracts with `requires:` and `ensures:` that inspect `result`
- Method chaining (`Board(...).add(...).add(...)`)
- `vey describe` — JSON with functions, contracts, structs, enums, traits
- `vey check --json` — structured diagnostics (also shown for `badsyntax.vyr`)

## Files

- `main.vyr` — Veyro program
- `badsyntax.vyr` — deliberately invalid file used to show diagnostics
- `inspect.py` — agent-style report builder
