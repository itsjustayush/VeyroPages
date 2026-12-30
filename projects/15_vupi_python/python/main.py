import importlib.util
import math
import statistics
import sys

has_math = "true" if importlib.util.find_spec("math") is not None else "false"
has_fake = "true" if importlib.util.find_spec("torch_not_installed_xyz") is not None else "false"
hyp = int(math.hypot(3, 4))
avg = int(statistics.mean([10, 20, 30]))
ver = sys.version.split()[0]
print(f"vupi=ok has_math={has_math} has_fake={has_fake}")
print(f"hypot={hyp} mean={avg} py_major={ver[:2]}")
