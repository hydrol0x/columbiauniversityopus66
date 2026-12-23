# brick tone against distance (grazing angle) inside each frame: film and ours
import sys,glob,os,numpy as np,cv2; sys.path.insert(0,sys.path[0]); from gsr import M
S='/tmp/claude-0/s/948675706019/scratchpad/'; F=os.environ.get('FULL',S+'full/'); lin=lambda c:((c/255.+.055)/1.055)**2.4; ED=[3,4.5,6.5,10,16,28]; acc=[]
for s in map(int,sys.argv[2].split(',')):
    i=cv2.imread(F+f'{s:04d}.png'); n=np.load(F+f'{s:04d}.npz'); ids=(n['id'][...,0] if n['id'].ndim==3 else n['id']).astype(int)-1; z=n['z']/50.; m=np.isin(ids,[M.index('M_'+q) for q in sys.argv[1].split(',')]); m=cv2.erode(m.astype(np.uint8),np.ones((7,7)))>0; u,r=[lin(cv2.GaussianBlur(x,(0,0),1.2).astype(float))[...,::-1] for x in (i[:,:640],i[:,640:])]
    row=[]
    for a,b in zip(ED[:-1],ED[1:]):
        k=m&(z>=a)&(z<b); row.append((np.median(u[k],0),np.median(r[k],0)) if k.sum()>250 else (np.full(3,np.nan),)*2)
    row=np.array(row); acc.append(row); f=lambda x:' '.join(f'{q[1]:.3f}({q[0]/q[1]:.2f},{q[2]/q[1]:.2f})' for q in x); print(s,'film',f(row[:,0])); print('    ours',f(row[:,1]))
A=np.array(acc); base=A[:,2:3]; q=A/base; print('relative to 6.5-10 m: film',np.nanmedian(q[:,:,0],0).round(2).tolist()); print('ours',np.nanmedian(q[:,:,1],0).round(2).tolist())
