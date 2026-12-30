import base64
import hashlib
import shutil
import sqlite3
import tempfile
import tomllib
from pathlib import Path

msg = "VeyroLang v0.6!"
hx = msg.encode().hex()
b64 = base64.b64encode(msg.encode()).decode()
digest = hashlib.sha256(b"abc").hexdigest()
print(f"hex_ok={'true' if bytes.fromhex(hx).decode() == msg else 'false'} b64_ok={'true' if base64.b64decode(b64).decode() == msg else 'false'}")
print(f"sha256={digest}")

cfg = tomllib.loads('[service]\nhost = "127.0.0.1"\nport = 8080\ntls = false\n')
print(f"toml={cfg['service']['host']}:{cfg['service']['port']} tls={'true' if cfg['service']['tls'] else 'false'}")

rows = [{"id": 1, "name": "Ada"}, {"id": 2, "name": "Alan"}]
hits = [r for r in rows if r["name"] == "Ada"]
rows = [r for r in rows if r["id"] != 1]
print(f"db_hits={len(hits)} db_after_delete={len(rows)}")

if shutil.which("sqlite3"):
    with tempfile.NamedTemporaryFile(suffix=".sqlite") as tf:
        con = sqlite3.connect(tf.name)
        con.execute("CREATE TABLE t (id INTEGER, label TEXT)")
        con.execute("INSERT INTO t VALUES (1, 'veyro')")
        con.commit()
        qrows = con.execute("SELECT id, label FROM t").fetchall()
        con.close()
        print(f"sqlite_rows={len(qrows)} label={qrows[0][1]}")
else:
    print("sqlite_rows=unavailable")
