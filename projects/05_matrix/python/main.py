"""Python version of VeyroPages 05 — Integer matrix multiplication."""

import os


def make_matrix(n, seed_start):
    seed = seed_start
    m = []
    for _ in range(0, n):
        row = []
        for _ in range(0, n):
            seed = (seed * 31337 + 123) % 1000003
            row.append(seed % 1000)
        m.append(row)
    return m


def matmul(a, b, n):
    c = []
    for _ in range(0, n):
        row = []
        for _ in range(0, n):
            row.append(0)
        c.append(row)
    for i in range(0, n):
        for k in range(0, n):
            aik = a[i][k]
            for j in range(0, n):
                c[i][j] = (c[i][j] + aik * b[k][j]) % 1000000007
    return c


n = int(os.environ.get("N", "12"))
a = make_matrix(n, 42)
b = make_matrix(n, 99)
c = matmul(a, b, n)

total = 0
diag = 0
for i in range(0, n):
    diag = (diag + c[i][i]) % 1000000007
    for j in range(0, n):
        total = (total + c[i][j]) % 1000000007

print(f"n={n} total={total} diag={diag}")
