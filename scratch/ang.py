import cv2,numpy as np,json,collections
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/948675706019/scratchpad/'
exec(open(S+'matbias.py').read().split("s=open(R)")[0].split("K=[k")[0].split("def one")[0]); s=open(R).read()
import re
e=[x for x in re.findall(r'\b([LM]_\w+)',s[s.index('enum'):s.index('M_COUNT')])]; names=[]; [names.append(x) for x in e if x not in names and x!='M_LAYERS']
P={int(float(k)):v for k,v in json.load(open(S+'poses_pool.json')).items()}
def one(k):
    i=cv2.imread(S+f'full2/{k:04d}.jpg'); w=640; d=np.load(S+f'full2/{k:04d}.npz')['id']; m=d[...,0].astype(int)-1; nz=d[...,3]/127.5-1
    rgb=[cv2.GaussianBlur((x[...,::-1]/255.)**2.2,(0,0),3) for x in (i[:,:w],i[:,w:])]; a,b=[x@np.array([.2126,.7152,.0722]) for x in rgb]
    yaw,pit,fov=P[k][3:6]; f=180/np.tan(np.radians(fov)/2); y,x=np.mgrid[:360,:640]; dy=(180-y)/f; dx=(x-320)/f; p=np.radians(pit); up=np.cos(p)*dy+np.sin(p); el=np.degrees(np.arcsin(up/np.sqrt(1+dx**2+dy**2)))
    u=m.astype(np.uint8); ok=(a>.012)&(b>.012)&(a<.8)&(b<.8)&(m>=0)&(cv2.erode(u,np.ones((7,7)))==cv2.dilate(u,np.ones((7,7)))); q=np.log2(np.maximum(b,1e-6)/np.maximum(a,1e-6))
    wl=ok&(np.abs(nz)<.3); 
    if wl.sum()<3000: return []
    ref=np.median(q[wl]); t=ok&(nz>.7)&(el<0); r1=[np.log2(np.maximum(c[...,0],1e-4)/np.maximum(c[...,1],1e-4)) for c in rgb]; sel=np.flatnonzero(t)[::11]
    return np.stack([m.flat[sel],-el.flat[sel],q.flat[sel]-ref,(r1[1]-r1[0]).flat[sel],np.full(len(sel),k),np.log2(a).flat[sel]-np.median(np.log2(a[wl]))])
K=[k for k in r if r[k][1]<.68 and k in P]
with ThreadPoolExecutor(3) as ex: O=[o for o in ex.map(one,K) if len(o)]
A=np.hstack(O); B=[0,3,6,10,15,22,32,60]
print('%-15s'%'elevation down',*['%5d+'%b for b in B[:-1]])
for u in [-9]+[x for x,_ in collections.Counter(A[0].astype(int)).most_common(16)]:
    t=A if u==-9 else A[:,A[0]==u]; row=[]; row2=[]
    for lo,hi in zip(B,B[1:]):
        g=t[:,(t[1]>=lo)&(t[1]<hi)]; row.append('%6.2f'%np.median(g[2]) if g.shape[1]>150 and len(set(g[4]))>2 else '     .'); row2.append('%6.2f'%np.median(g[5]) if g.shape[1]>150 and len(set(g[4]))>2 else '     .')
    print('%-15s'%('all' if u==-9 else names[u][2:]),*row,'  red/green %5.2f  frames %d'%(np.median(t[3]),len(set(t[4])))); 
    if u==-9: print('%-15s'%' film vs walls',*row2)
