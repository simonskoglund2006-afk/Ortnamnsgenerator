from pandas import DataFrame
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from mpl_toolkits.basemap import Basemap
import numpy as np
import time as t

SETTINGS = {
    "title": "Sverige",
    "minlon":3, "maxlon":27,
    "minlat":54, "maxlat":70,
    "resolution": "l"
}

class Map:
    def __init__(
            self, 
            data: DataFrame | None = None, 
            settings: dict = SETTINGS, 
            map_type: str | None = "mpl"
            ):
        st = t.time()

        self.df = data
        self.fig, self.ax = plt.subplots()

        self.ax.set_title(settings["title"])
        self.ax.set_xlabel("Eastling")
        self.ax.set_ylabel("Northling")

        self.bm = self.draw_map(map_type, settings)
        # self.cmap = plt.get_cmap("viridis")
        self.cmap = cmap = LinearSegmentedColormap.from_list("my_grad", ["#FF0000", "#FF7F00", "#FFFF00", "#00FF00", "#0000FF", "#4B0082", "#9400D3"]) 
        print("took:",t.time()-st, "s to draw")
        print("map made")
    
    def on_click(self, callback): 
        def _handler(event):
            
            if event.inaxes != self.ax or self.fig.canvas.toolbar.mode != "":
                return
            if event.button == 1: 
                lon, lat  = self.bm(event.xdata, event.ydata, inverse=True)
                
                predicted, kind = callback(lat, lon)
                
                if getattr(self, "scatters", None) is not None:
                    for scatter in self.scatters:
                        scatter.remove()
                 
                colors = self.cmap(np.linspace(0, 1, len(predicted)))[::-1]
                
                self.scatters = []
                for i, p in enumerate(predicted):
                    scatter = self.scatter_all(p, kind, c=colors[i], a=0.6, s=2,
                        zorder=(len(predicted)-(i+1)))
                    self.scatters.append(scatter)
                
                leg = self.ax.legend(fontsize="small", loc="upper right", markerscale=6)
                leg.set_zorder(len(predicted))

                if getattr(self, "dot", None) is not None:
                    self.dot.remove()
                self.dot, = self.ax.plot(event.xdata, event.ydata,"r+", markersize=6)
    
                self.fig.canvas.draw_idle()

        self.fig.canvas.mpl_connect("button_press_event", _handler)
    
    def scatter_all(self, query, kind, c="gold", s=1, a=1, zorder=0):
        xy = self.find_all(query, kind, ["lon", "lat"])
        if xy is None:
            return
        X, y = xy.T.values.tolist()
        scatter = self.bm.scatter(X, y, label=query, 
            color=c, s=s, alpha=a, latlon=True, zorder=zorder)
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
            m.arcgisimage(service="World_Shaded_Relief", xpixels=3000, verbose=True)
            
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
        "resolution": "c"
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
    bm = Map(data, SETTINGS_PRESETS["sweden"], map_type="mpl")
    scatter = bm.scatter_all("hagen", "root", s=2, c="gold")
    if scatter is not None:
        bm.ax.legend(loc="upper right", markerscale=3)
    plt.show()
    
if __name__ == "__main__":
    main()