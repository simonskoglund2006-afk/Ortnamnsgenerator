import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

n = 10
cmap = plt.get_cmap("viridis") 
# cmap = LinearSegmentedColormap.from_list("my_grad", ["#1d4ed8", "#38bdf8", "#a7f3d0"])
colors = cmap(np.linspace(0, 1, n))

rng = np.random.default_rng(42)  # reproducible random generator

fig, ax = plt.subplots()

for i, c in enumerate(colors):
  x = rng.normal(loc=i * 2, scale=0.8, size=50)
  y = rng.normal(loc=i * 1.5, scale=0.8, size=50)
  ax.scatter(x, y, label=f"Group {i+1}", c=c, alpha=0.8)

ax.legend()
plt.show()