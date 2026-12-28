# Benchmarks

`bench.py` runs every benchmarked project twice: once with the Veyro CLI
(`node compiler/src/cli.ts run main.vyr`) and once with CPython
(`python3 python/main.py`). It checks that the printed output is identical
before it reports timings. It then writes `results.json` and `REPORT.md`.

```sh
python3 benchmarks/bench.py
```

What is measured:

- **Full process wall time** for each run (`subprocess.run`), including
  process startup, Veyro type checking, and Python parsing of the script.
- **Median of N runs** per case. `results.json` also keeps min, max and
  all raw times.
- **Veyro check only** — median time of `vey check main.vyr --json`, to show
  the parse + type-check cost without running the program.
- **Startup baseline** — median time to print `hi` in Veyro and Python.

Workload sizes are set with environment variables per case inside `bench.py`
(`CASES`). The same variables are passed to both languages.

Limitations (stated on purpose):

- Only CPython is compared. No Node.js, Rust, C or Go comparisons are run here.
- Veyro has no optimizing compiler yet. These numbers describe the current
  tree-walking interpreter, not the language's potential.
- Single machine, few repeats. Treat small differences as noise.
