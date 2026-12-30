import datetime
import json
import math
import posixpath
import re

print(f"gcd={math.gcd(48, 18)} lcm={math.lcm(12, 18)}")
print(f"clamp={int(max(0.0, min(10.0, 15.0)))} sqrt={int(math.sqrt(144.0))}")
print(f"trim={'  Veyro  '.strip()} rev={'abcd'[::-1]} pad={'7'.rjust(4, '0')}")
print(f"ext={posixpath.splitext('src/app/main.vyr')[1].lstrip('.')} norm={posixpath.normpath('a/b/../c/./d')}")
re_ok = "true" if re.search(r"^v[a-z]+\d+$", "veyro06") else "false"
re_all = "-".join(re.findall(r"\d+", "a1b22c333"))
print(f"re_match={re_ok} re_all={re_all}")
epoch = datetime.datetime.fromtimestamp(0, tz=datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
l24 = "true" if (2024 % 4 == 0 and (2024 % 100 != 0 or 2024 % 400 == 0)) else "false"
l25 = "true" if (2025 % 4 == 0 and (2025 % 100 != 0 or 2025 % 400 == 0)) else "false"
print(f"epoch={epoch} leap2024={l24} leap2025={l25}")
uniq = list(dict.fromkeys([3, 1, 2, 1, 3, 4]))
prod = 1
for x in uniq:
    prod *= x
print(f"uniq_len={len(uniq)} sum={sum(uniq)} prod={prod}")
chunks = [list(range(i, min(i + 2, 6))) for i in range(1, 6, 2)]
rstep = list(range(0, 10, 3))
print(f"chunks={len(chunks)} range_step={len(rstep)}")
obj = json.loads('{"lang":"veyro","ver":6}')
print("json=" + json.dumps(obj, separators=(",", ":")))
