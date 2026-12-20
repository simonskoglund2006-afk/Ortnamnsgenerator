"""Smoke test for the Ortsnamn API. Standard library only.

Usage:
  python smoke_test.py                                   # http://127.0.0.1:8000
  python smoke_test.py https://ortsnamn.simon.dlnd.co
"""
import json
import sys
import urllib.error
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000").rstrip("/")


def get(path: str):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "ortsnamn-smoke-test"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, r.headers.get("content-type", ""), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("content-type", ""), e.read()


def check(name: str, ok: bool, detail: str = "") -> bool:
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")
    return ok


results = []

s, ct, body = get("/health")
results.append(check("health", s == 200 and json.loads(body)["status"] == "ok", f"({s})"))

s, ct, body = get("/predictPlacename?lat=56.2&lon=14.6")
data = json.loads(body) if s == 200 else {}
results.append(check("predictPlacename", s == 200 and bool(data.get("efterled")), f"({s}) {data}"))

s, _, _ = get("/predictPlacename?lat=999&lon=14.6")
results.append(check("predictPlacename rejects bad lat", s == 422, f"({s})"))

s, ct, body = get("/generateHeatmap?efterled=torp")
is_png = body[:8] == b"\x89PNG\r\n\x1a\n"
results.append(check("generateHeatmap", s == 200 and ct == "image/png" and is_png,
                     f"({s}, {ct}, {len(body)} bytes)"))
if is_png:
    with open("heatmap_smoke.png", "wb") as f:
        f.write(body)
    print("       saved heatmap_smoke.png")

s, _, _ = get("/generateHeatmap")
results.append(check("generateHeatmap requires efterled", s == 422, f"({s})"))

print(f"\n{sum(results)}/{len(results)} passed against {BASE}")
sys.exit(0 if all(results) else 1)
