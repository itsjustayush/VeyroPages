# 06 — Word Frequency Count

Reads a text file, normalises it, splits it into words and counts
frequencies with a `Map<String, Int>`. Prints the total, the number of
unique words and the top five words (count descending, then alphabetical).

## Run

```sh
vey run projects/06_wordcount/main.vyr
REPEAT=10 vey run projects/06_wordcount/main.vyr
python3 projects/06_wordcount/python/main.py
```

Environment variables:

- `DATA` — path to the text file (default `projects/06_wordcount/data/sample.txt`)
- `REPEAT` — count the words this many times (default `1`)

Run commands from the VeyroPages repository root.

## What it shows

- File I/O with `read_file()`
- `String` methods: `lower`, `replace`, `split`
- `Map<String, Int>` with `.get(key, default)` and `.set()`
- Sorting a list with a custom comparator lambda that has a block body
- `for` over a list of punctuation strings

## Files

- `main.vyr` — Veyro version
- `python/main.py` — the same algorithm in Python
- `data/sample.txt` — small sample text
- `../../REPORT.md` — benchmark report
