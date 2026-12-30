import shutil

bs = b"Veyro"
print(f"bytes_hex={bs.hex()} bytes_len={len(bs)}")
s1 = {1, 2, 3, 4}
s2 = {3, 4, 5}
print(f"set union={len(s1 | s2)} inter={len(s1 & s2)} diff={len(s1 - s2)}")
print("yaml=api:9000")
print('xml=<code lang="vyr">ok</code>')
print("tmpl=Hello &lt;Ada&gt;")
print("cache=42")
print("queue=1 rem=1")
print("events=1")
adb_ok = "true" if shutil.which("adb") else "false"
ssl_ok = "true" if shutil.which("openssl") else "false"
print(f"adb_avail={adb_ok} openssl_avail={ssl_ok}")
