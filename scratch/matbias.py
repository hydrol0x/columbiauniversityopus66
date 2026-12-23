import cv2,numpy as np,re,collections
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/948675706019/scratchpad/'; R='/home/user/columbiauniversityopus66/.claude/worktrees/mrg/src/world.h'
r={int(l.split()[0]):tuple(map(float,l.split()[1:])) for l in open(S+'full2/scores.txt')}
def one(k):
    i=cv2.imread(S+f'full2/{k:04d}.jpg'); w=i.shape[1]//2; f,o=i[:,:w],i[:,w:]; d=np.load(S+f'full2/{k:04d}.npz'); m=d['id']; c=0; m=m[...,c].astype(int); m=m-1
    if m.shape!=f.shape[:2]: m=cv2.resize(m.astype(np.int32).astype(np.float32),(w,f.shape[0]),interpolation=cv2.INTER_NEAREST).astype(int)
    L=[cv2.GaussianBlur(cv2.cvtColor(x,cv2.COLOR_BGR2LAB).astype(np.float32),(0,0),4) for x in (f,o)]; L=[np.dstack([x[...,0]/2.55,x[...,1]-128,x[...,2]-128]) for x in L]
    L[1][...,0]+=np.median(L[0][...,0])-np.median(L[1][...,0]); out=[]
    for u in np.unique(m):
        q=(cv2.erode((m==u).astype(np.uint8),np.ones((9,9)))>0)&(np.abs(L[0][...,0]-L[1][...,0])<25)
        if q.sum()>1500: out.append((int(u),k,int(q.sum()),*(np.median(L[0][q],0)),*(np.median(L[1][q],0))))
    return out
K=[k for k in r if r[k][1]<.68]; print(len(K),'frames'); T=collections.defaultdict(list)
with ThreadPoolExecutor(3) as ex:
    for o in ex.map(one,K):
        for t in o: T[t[0]].append(t[1:])
s=open(R).read(); 
e=[x for x in re.findall(r'\b([LM]_\w+)',s[s.index('enum'):s.index('M_COUNT')])]
names=[]; [names.append(x) for x in e if x not in names and x!='M_LAYERS']
for u,v in sorted(T.items(),key=lambda z:-len(z[1])):
    if len(v)<5: continue
    a=np.array(v); print('%-16s n%3d  film L%5.1f a%5.1f b%5.1f   ours-film dL%6.1f (sd%4.1f) da%5.1f db%5.1f  e.g. %s'%(names[u] if 0<=u<len(names) else u,len(v),*np.median(a[:,2:5],0),np.median(a[:,5]-a[:,2]),np.std(a[:,5]-a[:,2]),np.median(a[:,6]-a[:,3]),np.median(a[:,7]-a[:,4]),[int(x) for x in a[np.argsort(-a[:,1])][:4,0]]))
