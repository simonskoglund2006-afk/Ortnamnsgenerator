from shapely.geometry import MultiPolygon, Polygon

from shapely.plotting import patch_from_polygon

from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection
import matplotlib.pyplot as plt
from json import load

water_fp = r"C:\Users\simon\OneDrive - BTH Student\Dokument\Projects\Ortsnamngeneration\RE\JSON\water.json"
with open(water_fp, "r", encoding="utf-8-sig") as f:
    water_elements = load(f)["elements"]

# land_fp = r"C:\Users\simon\OneDrive - BTH Student\Dokument\Projects\Ortsnamngeneration\RE\JSON\land.json"
# with open(land_fp, "r", encoding="utf-8-sig") as f:
#     land_elements = load(f)

 
def geom(m):
    return [(v["lon"], v["lat"]) for v in m["geometry"]]

def contains(shell: tuple, hole: tuple):

    pass

def unsigned_area(shape):
    A = 10
    return A 

def findShell(geom_tb, shells, hole):
    c_shells = []
    for shell in shells:
        if contains(shell, hole):
            c_shells.append(shell) 
    c = sorted(c_shells, key = lambda x: unsigned_area(x))
    return c[0]

patches = []
for e in water_elements:
    pols = []
    if e["type"]=="way":
        pols.append(Polygon(geom(e)))
    if e["type"]=="relation":
        members = e["members"]
        geom_tb = {i: geom(m) for i, m in enumerate(members)}

        shells = []
        holes = []
        
        for i, m in enumerate(members):
            if m["role"] == "outer": 
                shells.append(i)
            elif m["role"] == "inner":
                holes.append(i)
        
        
        shapes = {}
        for hole in holes:
            c_shells = []
            for shell in shells:
                if contains(geom_tb[shell], geom_tb[hole]):
                    c_shells.append(shell) 
                
        # shapes = {} # (shell, (hole1, hole2))
        
        # shapes = {} # (shelli: (holeii, hole2i))

        
        for shape in shapes:
            pols(MultiPolygon((shape, shapes[shape])))
    for pol in pols:
        patches.append(patch_from_polygon(pol))

pc = PatchCollection(patches)





