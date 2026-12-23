import sys,os,glob,numpy as np,cv2; sys.path.insert(0,'tools'); import light_fit as F
d=sys.argv[1]; N=F.materials(); names={k:i for i,k in enumerate(N)} if not isinstance(N,dict) else N
print(type(N), list(N)[:3] if not isinstance(N,dict) else list(N.items())[:3])
def ix(n):
    for i,k in (enumerate(N) if not isinstance(N,dict) else N.items()):
        if k in (n,'M_'+n): return i
    for k,i in (N.items() if isinstance(N,dict) else []):
        if k in (n,'M_'+n): return i
C,L,H=ix('BRICK_CHAPEL'),ix('LIMESTONE'),ix('BRICK_HALL'); print(C,L,H)
for p in sorted(glob.glob(d+'/*.npz')):
    q=dict(np.load(p)); i=q['id']; 
    if min((i==C).sum(),(i==L).sum())<1500: continue
    film,seen=F.align(q['film'],q['rgb']); f=(film[...,::-1]/255.)**2.2; o=(q['rgb'][...,::-1]/255.)**2.2; r=[]
    for m in (C,L):
        k=cv2.erode(((i==m)&(seen>.45)).astype(np.uint8),np.ones((5,5)))>0
        if k.sum()<300: break
        r.append((o[k].mean(0)/f[k].mean(0),k.sum(),q['z'][k].mean()))
    if len(r)==2: print(os.path.basename(p)[:4],'chapel ours/film',r[0][0].round(2),r[0][1],'%.0f m'%r[0][2],'| limestone',r[1][0].round(2),r[1][1],'%.0f m'%r[1][2],'| ratio',(r[0][0]/r[1][0]).round(2))
