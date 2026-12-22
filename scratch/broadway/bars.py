import sys,cv2,json,numpy as np,os
os.chdir('/tmp/claude-0/s/948675706019/scratchpad'); a=sys.argv; sys.argv=['x']
src=open('crop.py').read().split('\nif __name__')[0]; src='\n'.join(l for l in src.splitlines() if not l.startswith('crop(')); exec(src)
import scipy.ndimage as nd
x0,x1=float(a[1]),float(a[2])
for q in a[3:]:
    y0,y1=map(float,q.split(',')); im=crop(x0,y0,x1,y1,25).astype(float).mean(2); p=np.log(im+20).mean(0); p=p-nd.uniform_filter1d(p,33); p=nd.gaussian_filter1d(p,2); k=[i for i in range(2,len(p)-2) if p[i]==p[i-2:i+3].max() and p[i]>.06]; print(q,[round(float(x0+i/25),2) for i in k])
