# import matplotlib
from pandas import read_csv, DataFrame
from sklearn.neighbors import KNeighborsClassifier
import numpy




class KNN:
    def __init__(self):
        self.model = None

    def train(self, X, y, n_neighbors: int = 10):
        knn = KNeighborsClassifier(n_neighbors, weights="distance") 
        # testa weights="distance"

        knn.fit(X, y)

        self.model = knn
        print("KNN fitted")

    def pred(self, X_pred: list):
        y_pred = self.model.predict(X_pred)
        # print(y_pred[0])
        return y_pred

    def heatmap(self, efterled): pass


if __name__ == "__main__":
    X, y = [[3], [4], [2]], [1, 2, 3]   
    
    knn = KNN()
    knn.train(X,y,n_neighbors=2)
    X_pred = [[3], [2], [3], [3], [4]]
    pred_lst = knn.pred(X_pred)

    print(f"predicted: {pred_lst}")