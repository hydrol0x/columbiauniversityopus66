import sys,cv2,subprocess
o,x0,y0,x1,y1,p=sys.argv[1],*map(float,sys.argv[2:7])
subprocess.run(['python3','oc.py',o,str(x0),str(y0),str(x1),str(y1),str(p)],cwd='/tmp/claude-0/s/948675706019/scratchpad',stdout=subprocess.DEVNULL)
from oo_grid import grid
i=cv2.imread(o); cv2.imwrite(o,grid(i,x0,y1,p)); print(i.shape)
