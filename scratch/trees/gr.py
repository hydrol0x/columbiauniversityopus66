"""gr.py OUT k x0 y0 x1 y1 step SEC...  grids stacked"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/trees')
from geo import *
a=sys.argv; box=tuple(int(q) for q in a[3:7]); cv2.imwrite(a[1],np.vstack([grid(float(s),box,int(a[2]),int(a[7])) for s in a[8:]]),[1,92])
