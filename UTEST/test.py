import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from matplotlib.widgets import Button


MID = 0.5

fig, ax = plt.subplots()
fig.subplots_adjust(bottom=0.15)      

def make_button(func, label, l=0.5, b=0.03, w=0.07, h=0.07): # [left, bottom, width, height]
  btn_ax = fig.add_axes([l-w/2, b-h/2, w, h])
  btn = Button(btn_ax, label)
  btn.on_clicked(func)
  return btn  

btn1 = make_button(lambda x: print(f"pressed btn 1"), "1", l=0.5, b=0.5)
# btn2 = make_button(lambda x: print(f"pressed btn 2"), "2", l=0, b=0, w=0.5, h=0.5)


# n = 10
# btns = []
# print(ax.get_position())
# for i in range(1, n+1):
#   s = np.linspace(0.05, 2*MID-0.05, n)
#   btn = make_button(lambda x, i=i: print(f"pressed btn {i}"), str(i), l=s[i-1], b=0.03, w=0.06, h=0.06) # (l, b, w, h)
#   btns.append(btn)

plt.show()

