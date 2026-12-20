from training import KNN
from heatmap import Map
from pandas import read_csv, DataFrame
import numpy


title = "Sverige"
bounds = {
    "minlon":3, "maxlon":27,
    "minlat":54, "maxlat":70,
    "resolution": "h"
    }

m = Map(title, bounds)


fp = r"C:\Users\simon\OneDrive - BTH Student\Dokument\Projects\Ortsnamngeneration\RE\CSV\segmented_pn.csv"
X_cols, y_col = ["lat", "lon"], ["root"] ## id, name, efterled, andelse, gen_led, place

X, y = read_csv(fp, sep=",", usecols=X_cols).to_numpy(), 
read_csv(fp, sep=",", usecols=y_col).to_numpy().ravel()

# X, y = df[X_cols], df[y_col].to_numpy().ravel()

knn = KNN()
knn.train(X, y)

X_pred = [  
    [56.2,14.6],
    [62.2,18.4],
    [60.0,14.1],
    [57.4,15.34],
    [57.47,18.49]
]

pred_lst = knn.pred(X_pred)
print(f"predicted: {", ".join(pred_lst)}")
