"""Python version of VeyroPages 06 — Word frequency count."""

import os

repeat = int(os.environ.get("REPEAT", "1"))
path = os.environ.get("DATA", "projects/06_wordcount/data/sample.txt")

with open(path, encoding="utf-8") as f:
    text = f.read().lower()

for ch in [".", ",", ";", ":", "!", "?", '"', "'", "(", ")", "[", "]", "-", "_", "\n", "\t"]:
    text = text.replace(ch, " ")
words = [w for w in text.split(" ") if len(w) > 0]

counts = {}
for _ in range(0, repeat):
    for w in words:
        counts[w] = counts.get(w, 0) + 1

unique = sorted(counts.keys(), key=lambda w: (-counts[w], w))

print(f"words={len(words) * repeat} unique={len(unique)}")
for i in range(0, min(5, len(unique))):
    w = unique[i]
    print(f"{i + 1}. {w}: {counts.get(w, 0)}")
