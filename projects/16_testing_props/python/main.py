assert 6 * 7 == 42
assert "veyro" != "python"
assert 10 > 3
assert not (10 < 3)
approx = "true" if abs((0.1 + 0.2) - 0.3) <= 0.0001 else "false"
state = 0xD1B54A32D192ED03
MASK = (1 << 64) - 1
def next_sample(lo, hi):
    global state
    state = (state ^ ((state << 13) & MASK)) & MASK
    state = (state ^ (state >> 7)) & MASK
    state = (state ^ ((state << 17) & MASK)) & MASK
    return lo + (state % (hi - lo + 1))

for _ in range(100):
    x = next_sample(-1000, 1000)
    assert x + 0 == x and 0 + x == x
for _ in range(100):
    x = next_sample(-1000, 1000)
    assert -(-x) == x
for _ in range(100):
    x = next_sample(-1000, 1000)
    assert x * x >= 0
print(f"approx={approx} props=true trials=300")
