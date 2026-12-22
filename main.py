from heatmap import Map
from training import KNN
import matplotlib.pyplot as plt
from pandas import read_csv


X_cols, y_col = ["lat", "lon"], ["efterled"]
fp = r"Ortnamnsgenerator\CSV\segmented_pn.csv"
data = read_csv(fp, sep=",")

knn = KNN(data, X_cols, y_col, n_neigh=200)
m = Map(data, map_type="mpl")

N = 10

def handle(lat, lon):
    pred = knn.pred_n([[lat, lon]], N)
    # print(f"clicked lat={lat:.5f}, lon={lon:.5f}, n pred: {pred[0]}")
    return pred[0], *y_col

# print("here")
m.on_click(handle)
# print("or here")

plt.show()

print("exit")

