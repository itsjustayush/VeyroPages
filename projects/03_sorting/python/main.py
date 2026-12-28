"""Python version of VeyroPages 03 — Merge sort over pseudo-random integers."""

import os


def merge_sort(items):
    if len(items) <= 1:
        return items
    mid = int(len(items) / 2)
    left = merge_sort(items[:mid])
    right = merge_sort(items[mid:])

    out = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    while i < len(left):
        out.append(left[i])
        i += 1
    while j < len(right):
        out.append(right[j])
        j += 1
    return out


n = int(os.environ.get("N", "200"))
seed = 42
data = []
for _ in range(0, n):
    seed = (seed * 31337 + 123) % 1000003
    data.append(seed)

sorted_items = merge_sort(data)

total = 0
ordered = True
for i in range(0, n):
    total += sorted_items[i]
    if i > 0 and sorted_items[i] < sorted_items[i - 1]:
        ordered = False

ordered_text = "true" if ordered else "false"
print(
    f"n={n} first={sorted_items[0]} last={sorted_items[n - 1]} "
    f"sum={total} ordered={ordered_text}"
)
