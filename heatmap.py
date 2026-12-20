from pandas import read_csv, read_json, DataFrame
import matplotlib.pyplot as plt
from mpl_toolkits.basemap import Basemap
from math import atan, exp, pi
import numpy as np
import time as t
from training import KNN
R = 6378137


class Map:
    def __init__(self, title, bounds, map_type="white"):
        self.fig, self.ax = plt.subplots()
        fp = r"C:\Users\simon\OneDrive - BTH Student\Dokument\Projects\Ortsnamngeneration\RE\CSV\segmented_pn.csv"
        self.df =  read_csv(fp, sep=",")

        st = t.time()
        
        self.ax.set_title(title)
        self.ax.set_xlabel("Eastling")
        self.ax.set_ylabel("Northling")
        
        self.pred_text = self.fig.text(0.5, 0.02, "Hulta",
            ha="center", va="bottom", fontsize=12)
        self.pred_text.set_color("red")

        
        print("map init")

       
        cid = self.fig.canvas.mpl_connect("button_press_event", self._on_click)

        self.knn = self.KNN_init()

        self.bm = self.draw_map(map_type, bounds)

        print("took:",t.time()-st, "s to draw")
        plt.show()
        print("map done")

    def KNN_init(self):
        knn = KNN()

        X_cols, y_col = ["lat", "lon"], ["root"] ## id, name, efterled, andelse, gen_led, place
        X, y = self.df[X_cols].to_numpy(),self.df[y_col].to_numpy().ravel()

        knn.train(X, y, n_neighbors=100)
        
        return knn

    def _on_click(self, event):
        fig, ax = self.fig, self.ax

        if event.inaxes != ax: return
        if fig.canvas.toolbar.mode != "": return

        if event.button == 1: # 1=Left MB, 2=Middle MB, 3=Right MB
            lon, lat  = self.bm(event.xdata, event.ydata, inverse=True)
            predicted = self.knn.pred([[lat, lon]])
            # print(f"Clicked at lat={lat:.5f}, lon={lon:.5f}")
            
            self.set_pred_text(*predicted)

            if getattr(self, "scatter", None) is not None:
                self.scatter.remove()
                self.scatter = None
            c = ["gold","","",""]
            self.scatter = self.scatter_all(*predicted, c="gold")
            
            if getattr(self, "dot", None) is not None:
                self.dot.remove()
            self.dot, = ax.plot(event.xdata, event.ydata, "ro", markersize=2)

            fig.canvas.draw_idle()

    def scatter_all(self, query, c, s=0.4):
        pns = self.find_all(query, ["lon", "lat"])
        
        xy = [[], []]
        for row in pns.itertuples():
            x, y = self.bm(*row[1:])
            xy[0].append(x), xy[1].append(y)

        scatter = self.bm.scatter(*xy, c=c, s=s)
        self.fig.canvas.draw_idle()
        return scatter    
    
    def set_pred_text(self, text):
        self.pred_text.set_text(text)
        self.fig.canvas.draw_idle()

    def find_all(self, query, return_cols):
        return self.df[self.df["efterled"] == query][return_cols]

    
    def draw_map(self, map_type, bounds, boundary=True, borders=False):
        m = Basemap(
            projection="merc",
            epsg=3857,
            llcrnrlon=bounds["minlon"],
            llcrnrlat=bounds["minlat"],
            urcrnrlon=bounds["maxlon"],
            urcrnrlat=bounds["maxlat"],
            resolution=bounds["resolution"],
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

BOUNDS_PRESET = {
    "sweden": { 
        "minlon":3, "maxlon":27,
        "minlat":54, "maxlat":70,
        "resolution": "h"
        },
    "world":{ 
        "minlon":-180, "maxlon":180,
        "minlat":-79, "maxlat":84,
        "resolution": "c"
        },
    "NA": {
        "minlon":-170, "maxlon":-50,
        "minlat":5, "maxlat":72,
        "resolution": "f"
        },
    "japan": {
        "minlon":110, "maxlon":170,
        "minlat":20, "maxlat":60,
        "resolution": "c"
        },
    } 

def main():
    bm = Map("Sverige", BOUNDS_PRESET["sweden"], map_type=None)

    
if __name__ == "__main__":
    main()