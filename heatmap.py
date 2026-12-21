from pandas import read_csv, read_json, DataFrame
import matplotlib.pyplot as plt
from mpl_toolkits.basemap import Basemap
from math import atan, exp, pi
import numpy as np
import time as t
from training import KNN

SETTINGS = {
    "title": "Sverige",
    "minlon":3, "maxlon":27,
    "minlat":54, "maxlat":70,
    "resolution": "l"
}

class Map:
    def __init__(
        self, 
        data: None = None, 
        s=SETTINGS, 
        map_type="white"
        ):
        st = t.time()

        self.df = data
        self.fig, self.ax = plt.subplots()

        self.ax.set_title(s["title"])
        self.ax.set_xlabel("Eastling")
        self.ax.set_ylabel("Northling")

        self.bm = self.draw_map(map_type, s)

        print("took:",t.time()-st, "s to draw")
        print("map made")
    
    def on_click(self, callback): 
        def _handler(event):
            if event.inaxes != self.ax or self.fig.canvas.toolbar.mode != "":
                return
            if event.button == 1: 
                lon, lat  = self.bm(event.xdata, event.ydata, inverse=True)
                colors = ["gold","lime","red","cornflowerblue","teal"]
                n = 5
                predicted, kind = callback(lat, lon, min(n, len(colors)))
                if getattr(self, "scatters", None) is not None:
                    for scatter in self.scatters:
                        scatter.remove()
                self.scatters = []    
                for i, p in enumerate(predicted):
                    scatter = self.scatter_all(p, k=kind, c=colors[i], a=0.5)
                    self.scatters.append(scatter)
                self.ax.legend(loc="upper right", markerscale=3)

                if getattr(self, "dot", None) is not None:
                    self.dot.remove()
                self.dot, = self.ax.plot(event.xdata, event.ydata,"r+", markersize=3)
    
                self.fig.canvas.draw_idle()

        self.fig.canvas.mpl_connect("button_press_event", _handler)
    
    def scatter_all(self, query, k, c= "gold", s= 0.4, a=1):
        xy = self.find_all(query, k, ["lon", "lat"]).T.values.tolist()
        
        scatter = self.bm.scatter(*xy, latlon=True, label=query, c=c, s=s, alpha=a)
        self.fig.canvas.draw_idle()
        return scatter    
    
    def find_all(self, query: str, kind: str, ret_cols: list) -> DataFrame | None:
        if self.df is not None:
            return self.df[self.df[kind] == query][ret_cols]
        return

    def draw_map(self, map_type, s, boundary=True, borders=False):
        print("map init")
        m = Basemap(
            projection="merc",
            epsg=3857,
            llcrnrlon=s["minlon"],
            llcrnrlat=s["minlat"],
            urcrnrlon=s["maxlon"],
            urcrnrlat=s["maxlat"],
            resolution=s["resolution"],
            ax=self.ax
            )
        c = {
            "land":"forestgreen",
            "sea":"navy",
            "lake":"mediumblue", 
            "coast":"royalblue",
            "border":"black",
            }
        
        if map_type == "mpl": 
            if boundary:
                m.drawmapboundary(color=c["border"], fill_color=c["sea"], linewidth=2, zorder=0)
            else:
                self.ax.set_facecolor("blue")
            m.fillcontinents(color=c["land"],lake_color=c["lake"], zorder=1)
            m.drawrivers(color=c["lake"], linewidth=0.1, zorder=1)
            borders=True
            # m.drawcoastlines(color=c["coast"],linewidth=1.5, zorder=1)
        elif map_type == "topo": 
            self.bm.etopo()
        else: 
            m.arcgisimage(service="World_Shaded_Relief", xpixels=1000, verbose=True)
            
        if borders:
            m.drawcountries()
            m.drawstates(color="black", linestyle="dotted",linewidth=0.2)
        return m

SETTINGS_PRESETS = {
    "sweden": { 
        "title": "Sverige",
        "minlon":3, "maxlon":27,
        "minlat":54, "maxlat":70,
        "resolution": "h"
        },
    "world":{
        "title": "World",
        "minlon":-180, "maxlon":180,
        "minlat":-79, "maxlat":84,
        "resolution": "c"
        },
    "NA": {
        "title": "North America",
        "minlon":-170, "maxlon":-50,
        "minlat":5, "maxlat":72,
        "resolution": "f"
        },
    "japan": {
        "title": "Japan",
        "minlon":110, "maxlon":170,
        "minlat":20, "maxlat":60,
        "resolution": "c"
        },
    } 

def main():
    data = None
    bm = Map(data, SETTINGS_PRESETS["sweden"], map_type="white")
    plt.show()
    
if __name__ == "__main__":
    main()