"""Python version of VeyroPages 04 — Fibonacci."""

import os


def fib_mod(n):
    a = 0
    b = 1
    i = 0
    while i < n:
        t = (a + b) % 1000000007
        a = b
        b = t
        i += 1
    return a


def fib_naive(n):
    if n <= 1:
        return n
    return fib_naive(n - 1) + fib_naive(n - 2)


n = int(os.environ.get("N", "10000"))
print(f"fib_mod({n})={fib_mod(n)} fib_naive(20)={fib_naive(20)}")
