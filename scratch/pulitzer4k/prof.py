# prof.py VIEW U0 V0 U1 V1 HALF [TAG]: mean linear tone across a line (from HALF px above to HALF px below), film | ours
import sys,os; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path[:0]=[S,S+'/pz4k_tools']
import film,cv2,numpy as np
v=sys.argv[1]; u0,v0,u1,v1,H=map(float,sys.argv[2:7]); f,s=film.view(v); T=sys.argv[7] if len(sys.argv)>7 else None
ims=[film.film(f,s)]+([cv2.imread(f'../pz4k_r/{T}/{f}_{s}.jpg')] if T else [])
n=200; t=np.linspace(0,1,n); 
for k,i in enumerate(ims):
    l=(i.astype(np.float32)/255)**2.2; g=l.mean(2); out=[]
    # follow the darkest line near the given one
    off=0; best=None
    for o in np.arange(-H*.7,H*.7,1.):
        x=(u0+(u1-u0)*t).astype(np.float32); y=(v0+(v1-v0)*t+o).astype(np.float32); m=cv2.remap(g,x[None],y[None],1).mean()
        if best is None or m<best: best=m; off=o
    print('film' if k==0 else 'ours','darkest at',off)
    for o in np.arange(-H,H+.1,1.):
        x=(u0+(u1-u0)*t).astype(np.float32); y=(v0+(v1-v0)*t+off+o).astype(np.float32); m=cv2.remap(l,x[None],y[None],1)[0].mean(0); out.append((o,m))
    ref=np.mean([m.mean() for o,m in out[:3]]); print(' '.join(f'{int(o)}:{m.mean()/ref:.2f}' for o,m in out)); print('   face RGB',np.round(out[0][1][::-1]*100,1))
