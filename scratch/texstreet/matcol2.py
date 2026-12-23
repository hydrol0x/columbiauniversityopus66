# colour of every material against the film over all scored frames, each frame's own exposure and white balance removed
import cv2,numpy as np,glob,os,re,sys
S='/tmp/claude-0/s/948675706019/scratchpad/texstreetj/shots/'; names=[n for n in re.findall(r'M_[A-Z0-9_]+',re.search(r'enum Mat[^{]*\{(.*?)\}',open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4c1237d7519643c6/src/world.h').read(),re.S).group(1)) if n!='M_LAYERS']
lo,hi=int(sys.argv[1]),int(sys.argv[2]); lin=lambda c:(c/255.)**2.2; sc={int(l.split()[0]):float(l.split()[2]) for l in open(S+'scores.txt')}; D={}
for f in sorted(glob.glob(S+'[0-9]*.png')):
    s=int(os.path.basename(f)[:-4])
    if not lo<=s<hi or sc.get(s,1)>.74: continue
    i=cv2.imread(f); n=np.load(f[:-4]+'.npz'); u,r=i[:,:640],i[:,640:]; ids=n['id'][...,0].astype(int)-1; z=n['z']/50.
    e=cv2.morphologyEx(ids.astype(np.float32),cv2.MORPH_GRADIENT,np.ones((5,5)))>0; u2,r2=lin(cv2.GaussianBlur(u,(0,0),1.5).astype(float))[...,::-1],lin(cv2.GaussianBlur(r,(0,0),1.5).astype(float))[...,::-1]
    for m in np.unique(ids):
        k=(ids==m)&~e&(z>0)&(z<70)
        if k.sum()>700 and 0<=m<len(names): D[(m,s)]=(np.log(np.median(u2[k],0)+1e-4)-np.log(np.median(r2[k],0)+1e-4),k.sum(),np.median(u[k],0)[::-1],np.median(r[k],0)[::-1])
F={s:np.zeros(3) for _,s in D}; M={m:np.zeros(3) for m,_ in D}
def med(v,w): v=np.array(v); w=np.sqrt(np.array(w,float)); return np.array([v[o:=np.argsort(v[:,c]),c][np.searchsorted(np.cumsum(w[o]),w.sum()/2)] for c in range(3)])
for _ in range(20):
    for s in F: q=[k for k in D if k[1]==s]; F[s]=med([D[k][0]-M[k[0]] for k in q],[D[k][1] for k in q])
    for m in M: q=[k for k in D if k[0]==m]; M[m]=med([D[k][0]-F[k[1]] for k in q],[D[k][1] for k in q])*len(q)/(len(q)+2.)
for m in sorted(M,key=lambda m:-sum(k[0]==m for k in D)):
    q=[k for k in D if k[0]==m]
    if len(q)<4: continue
    e=np.exp(M[m]); print(f"{names[m]:16} x {e[0]:.2f} {e[1]:.2f} {e[2]:.2f}  frames {len(q):3d} spread {np.mean([np.abs(D[k][0]-F[k[1]]-M[m]).mean() for k in q]):.2f}   film {np.median([D[k][2] for k in q],0).round()}  ours {np.median([D[k][3] for k in q],0).round()}")
if len(sys.argv)>3:
    for w in sys.argv[3].split(','):
        m=names.index(w); print(w)
        for k in sorted(k for k in D if k[0]==m): e=np.exp(D[k][0]-F[k[1]]); print(f"   {k[1]:5d} x {e[0]:.2f} {e[1]:.2f} {e[2]:.2f} px {D[k][1]:6d} film {D[k][2].round()} ours {D[k][3].round()}")
