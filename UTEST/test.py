import json
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch
from collections import defaultdict
import time as t
FP = r"C:\Users\simon\OneDrive - BTH Student\Dokument\Projects\Ortsnamngeneration\RE\JSON\water.json"


def geom(m):
    return ((v["lon"], v["lat"]) for v in m["geometry"])

def signed_area(r):
    x, y = np.array(r).T
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)

def oriented(ring, ccw=True):
    return ring if (signed_area(ring) > 0) == ccw else ring[::-1]

def stitch(ways):
    ends = defaultdict(list)
    for i, w in enumerate(ways):
        ends[w[0]].append(i)
        ends[w[-1]].append(i)
    used, rings = [False] * len(ways), []
    for i in range(len(ways)):
        if used[i]:
            continue
        used[i] = True
        ring = ways[i][:]
        while ring[0] != ring[-1]:
            nxt = next((j for j in ends[ring[-1]] if not used[j]), None)
            if nxt is None:
                break
            used[nxt] = True
            w = ways[nxt]
            if w[0] != ring[-1]:
                w = w[::-1]
            ring.extend(w[1:])
        rings.append(ring)
    return rings

def collect_rings(elements):
    rings = []
    member_ids = {m["ref"] for e in elements if e["type"] == "relation"
                  for m in e.get("members", []) if "ref" in m}

    for e in elements:
        if e["type"] == "way":
            # skip ways already covered by a relation, and open ways (streams etc.)
            if e["id"] in member_ids or not e.get("geometry"):
                continue
            r = geom(e)
            if len(r) > 3 and r[0] == r[-1]:
                rings.append(oriented(r, True))
        elif e["type"] == "relation":
            for role, ccw in (("outer", True), ("inner", False)):
                ways = [geom(m) for m in e.get("members", [])
                        if m.get("role") == role and m.get("geometry")]
                rings += [oriented(r, ccw) for r in stitch(ways) if len(r) > 3]
    return rings

def rings_to_path(rings):
    rings = [np.vstack((r, r[0])) for r in map(np.asarray, rings)]
    sizes = np.array([len(r) for r in rings])
    ends = np.cumsum(sizes) - 1
    codes = np.full(ends[-1] + 1, Path.LINETO, dtype=Path.code_type)
    codes[ends - sizes + 1] = Path.MOVETO
    codes[ends] = Path.CLOSEPOLY
    return Path(np.concatenate(rings), codes)

with open(FP, "r", encoding="utf-8-sig") as f:
    elements = json.load(f)["elements"]

print("collect rings")
t0 = t.time()
rings = collect_rings(elements)

print("rings:", len(rings))
t1 = t.time()
print(round(t1-t0, 4), "s")

fig, ax = plt.subplots()
ax.add_patch(PathPatch(rings_to_path(rings), fc="tab:blue", ec="none", antialiased=False))
ax.autoscale_view()
ax.set_aspect("equal")
print("show")
t2 = t.time()
print(round(t2-t1, 4), "s")
plt.show()
print("done")
t3 = t.time()
print(round(t3-t2, 4), "s")