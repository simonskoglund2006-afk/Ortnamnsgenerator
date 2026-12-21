# import matplotlib
from pandas import read_csv, DataFrame
from sklearn.neighbors import KNeighborsClassifier
import numpy

class KNN:
    def __init__(
            self,
            data=None, 
            X_cols=["lat", "lon"], 
            y_col=["efterled"], 
            n_neigh=10
            ):
        self.model = None
        X, y = data[X_cols].to_numpy(), data[y_col].to_numpy().ravel()

        self.train(X, y, n_neigh)

    def train(self, X, y, n_neigh: int = 10):
        knn = KNeighborsClassifier(n_neigh, weights="distance") # testa weights="distance"

        knn.fit(X, y)

        self.model = knn
        print("KNN fitted")

    def pred(self, X_pred: list):
        result = self.model.predict(X_pred)
        # print(y_pred[0])
        return result
    
    def pred_n(self, X_pred: list, n: int = 5): 
        y_hat = self.model.predict_proba(X_pred)
        result = []
        for y in y_hat:
            proba = list((self.model.classes_[i], float(proba)) for i, proba in enumerate(y))
            result.append([x[0] for x in sorted(proba, key=lambda proba: proba[1], reverse=True)][:n])
        return result

if __name__ == "__main__":
    X_cols, y_col = ["lat", "lon"], ["root"]
    fp = r"Ortnamnsgenerator\CSV\segmented_pn.csv"
    data = read_csv(fp, sep=",")
    
    knn = KNN(data, X_cols, y_col, n_neigh=30)
    
    # X = [[56.72907, 16.04230]]
    
    X = [  
        [56.2,14.6],
        [62.2,18.4],
        [60.0,14.1],
        [57.4,15.34],
        [57.47,18.49]
    ]
    
    pred = knn.pred(X)
    n_pred = knn.pred_n(X, n=3)
    print(pred[0])
    print(", ".join(n_pred[0]))
    # proba = list((knn.model.classes_[i], float(proba)) for i, proba in enumerate(proba))
    # proba = list(x[0] for x in sorted(proba, key=lambda proba: proba[1], reverse=True))
    # print(proba[0:5])