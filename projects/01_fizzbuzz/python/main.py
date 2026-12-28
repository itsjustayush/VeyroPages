"""Python version of VeyroPages 01 — FizzBuzz checksum."""

import os

n = int(os.environ.get("N", "100"))

fizz = 0
buzz = 0
fizzbuzz = 0
plain_sum = 0

for i in range(1, n + 1):
    hit = False
    if i % 3 == 0:
        fizz += 1
        hit = True
    if i % 5 == 0:
        buzz += 1
        hit = True
    if i % 15 == 0:
        fizzbuzz += 1
    if not hit:
        plain_sum += i

print(
    f"n={n} fizz={fizz} buzz={buzz} fizzbuzz={fizzbuzz} plain_sum={plain_sum}"
)
