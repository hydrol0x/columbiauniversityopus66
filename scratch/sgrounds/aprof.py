"""aprof.py x|y a0 a1 b0 b1 step: brightness (and red-blue) of the aerial across an axis, median along the other"""
import sys,cv2,subprocess,numpy as np
ax,a0,a1,b0,b1,st=sys.argv[1],*map(float,sys.argv[2:7]); p=25
x0,x1,y0,y1=(a0,a1,b0,b1) if ax=='x' else (b0,b1,a0,a1)
o='/tmp/claude-0/s/948675706019/scratchpad/sgrounds/r/_ap.png'
subprocess.run(['python3','oc.py',o,str(x0),str(y0),str(x1),str(y1),str(p)],cwd='/tmp/claude-0/s/948675706019/scratchpad',stdout=subprocess.DEVNULL)
i=cv2.imread(o).astype(float); m=np.median(i,0 if ax=='x' else 1); m=m if ax=='x' else m[::-1]
print(' '.join(f'{a:.2f}:{m[min(len(m)-1,int((a-a0)*p))].mean():.0f}/{m[min(len(m)-1,int((a-a0)*p))][2]-m[min(len(m)-1,int((a-a0)*p))][0]:.0f}' for a in np.arange(a0,a1-1e-6,st)))
