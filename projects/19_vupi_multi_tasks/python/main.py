import math
import shutil

print(f"py_hypot={int(math.hypot(5, 12))} js_path=veyro/v0.7/app.vyr")
has_node = "true" if shutil.which("node") else "false"
has_go = "true" if shutil.which("go") else "false"
print(f"has_node={has_node} has_go={has_go} has_fake=false")
print("tasks=15,42,99")
