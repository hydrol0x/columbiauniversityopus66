import sys,cv2,json,numpy as np,os
os.chdir('/tmp/claude-0/s/948675706019/scratchpad'); a=sys.argv; sys.argv=['x']
src=open('crop.py').read().split('\nif __name__')[0]; src='\n'.join(l for l in src.splitlines() if not l.startswith('crop(')); exec(src)
import scipy.ndimage as nd
y0,y1=float(a[1]),float(a[2]); im=crop(-160,y0,-120,y1,20).astype(float).mean(2); H=im.shape[0]
hp=im-nd.uniform_filter(im,(1,41)); 
for X in map(float,a[3:]):
    best=None
    c=[hp[:,int((X+d+160)*20)-2:int((X+d+160)*20)+3].mean(1) for d in np.arange(-.4,.41,.1)]; C=np.array(c); k=np.argmax([np.percentile(q,85) for q in C]); s=nd.uniform_filter1d(C[k],7); t=max(6,np.percentile(s,92)*.45); on=s>t; lab,n=nd.label(on); segs=[]
    for i in range(1,n+1):
        r=np.where(lab==i)[0]; L=(r[-1]-r[0])/20
        if L>1.2: segs.append((round(y1-r[-1]/20,1),round(y1-r[0]/20,1)))
    print(X,'at',round(X+np.arange(-.4,.41,.1)[k],1),segs[::-1])
