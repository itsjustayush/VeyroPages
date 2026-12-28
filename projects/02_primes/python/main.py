"""Python version of VeyroPages 02 — Sieve of Eratosthenes."""

import os

n = int(os.environ.get("N", "10000"))

sieve = []
for i in range(0, n + 1):
    sieve.append(True)
if n >= 0:
    sieve[0] = False
if n >= 1:
    sieve[1] = False

p = 2
while p * p <= n:
    if sieve[p]:
        j = p * p
        while j <= n:
            sieve[j] = False
            j = j + p
    p += 1

count = 0
total = 0
for i in range(2, n + 1):
    if sieve[i]:
        count += 1
        total += i

print(f"n={n} count={count} sum={total}")
