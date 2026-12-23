"""gg.py OUT DIR SEC x0 y0 w h [DIR SEC x0 y0 w h ...]: crops of film above ours with pixel grid (1920x1080), side by side"""
import cv2,numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/sgrounds/'
def g(d,s,x0,y0,w,h):
    i=cv2.imread(f'{S}{d}/tour_{int(s):04d}.jpg'); out=[]
    for o in (0,1080):
        c=i[o+y0:o+y0+h,x0:x0+w].copy()
        for x in range((x0+99)//100*100,x0+w,100): cv2.line(c,(x-x0,0),(x-x0,h),(0,255,255),1); cv2.putText(c,str(x),(x-x0+2,12),0,.4,(0,255,0),1)
        for y in range((y0+49)//50*50,y0+h,50): cv2.line(c,(0,y-y0),(w,y-y0),(0,255,255),1); cv2.putText(c,str(y),(2,y-y0-2),0,.4,(0,255,0),1)
        out.append(c)
    return np.vstack(out)
a=sys.argv; cv2.imwrite(a[1],np.hstack([g(a[k],a[k+1],*map(int,a[k+2:k+6])) for k in range(2,len(a),6)]))
