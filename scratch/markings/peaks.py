import sys,os,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; os.chdir(S); sys.path.insert(0,S)
import crop as C
from scipy.ndimage import gaussian_filter1d as g1
def prof(x0,y0,x1,y1,ax,ppm=12):      # ax 0: lines run along y (peaks in x); 1: along x (peaks in y)
    I=C.crop(x0,y0,x1,y1,ppm).astype(float); 
    if ax: I=I.transpose(1,0,2)[:,::-1]
    g=I.mean(2); b=g1(g,ppm*.9,1)+8; h=(g-b)/b; m=np.median(h,0)*.5+np.mean(np.clip(h,-.2,.3),0)*.5; q=(h>.05).mean(0)     # share of the length where it is bright
    y=((I[...,2]+I[...,1])/2-I[...,0]); y=np.mean(y-g1(y,ppm*.9,1),0); o0=y0 if ax else x0; out=[]
    m=g1(m,1.2)
    for i in range(2,len(m)-2):
        if m[i]>m[i-1] and m[i]>=m[i+1] and m[i]>.018: out.append(f"{o0+(i+.5)/ppm:.2f}{'Y' if y[i]>4 else ''}({m[i]*100:.0f},{q[i]*100:.0f})")
    return ' '.join(out)
if __name__=='__main__':
    a=sys.argv
    if a[1]=='ns':
        x0,x1,y0,y1,st=map(float,a[2:7]); y=y0
        while y<y1: print(f'{y:.0f}..{y+st:.0f}:',prof(x0,y,x1,y+st,0)); y+=st
    else:
        y0,y1,x0,x1,st=map(float,a[2:7]); x=x0
        while x<x1: print(f'{x:.0f}..{x+st:.0f}:',prof(x,y0,x+st,y1,1)); x+=st
