import html
import json
from urllib.parse import urlparse

safe = html.escape("<script>alert('x&y')</script>", quote=True).replace("&#x27;", "&#39;")
print(f"escaped={safe}")
doc = '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Veyro &amp; Friends</title></head><body><p>Ready</p></body></html>'
print(f"doc_len={len(doc)}")

body = json.dumps({"created": True, "id": 7}, separators=(",", ":"))
print(f"resp=201 ct=application/json; charset=utf-8 body={body}")

u = urlparse("http://localhost:8080/api/items?limit=10")
print(f"url={u.scheme}://{u.hostname}:{u.port}{u.path}?{u.query}")

def router_match(pattern, path):
    ps = [s for s in pattern.strip("/").split("/") if s]
    xs = [s for s in path.strip("/").split("/") if s]
    if len(ps) != len(xs):
        return None
    out = {}
    for p, x in zip(ps, xs):
        if p.startswith(":"):
            out[p[1:]] = x
        elif p != x:
            return None
    return out

params = router_match("/users/:id/posts/:post", "/users/42/posts/9")
print(f"route id={params['id']} post={params['post']}")
print("miss=" + ("hit" if router_match("/users/:id", "/orders/1") else "miss"))
