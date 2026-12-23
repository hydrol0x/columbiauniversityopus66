# dr.py VARIANT... : the hung wall in drone1:184 and kid:938@14:30, Lab mean and spread over the pane parts
import sys,numpy as np,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/glass2'); A=sys.argv[1:]; sys.argv=[sys.argv[0]]
import stat_ as T
for q,suf in (('drone1:184',''),('kid:938','_at10231430clear')):
    f,s=q.split(':'); W=[('film',T.rect(T.F.film(*T.F.view(q)),q,3840))]
    for v in A:
        i=cv2.imread(T.S+v+f'/{f}_{int(s):04d}{suf}.png')
        if i is not None: W.append((v,T.rect(i,q,1920)))
    bad=np.zeros(W[0][1].shape[:2],bool)
    for _,r in W: bad|=(r==[255,0,255]).all(-1)
    C={}
    for n,r in W:
        r=r.astype(np.float32).copy(); r[bad]=np.nan; c=T.cells(np.nan_to_num(r,nan=255.)); 
        m=T.cells(np.repeat(bad[...,None],3,2).astype(np.float32)*255)[...,0]<1; C[n]=c[m]
        d=C[n]; print('%-11s %-5s'%(q,n),'mean',d.mean(0).round(1),'spread',d.std(0).round(1),'dE of means %.1f'%np.linalg.norm(d.mean(0)-C['film'].mean(0)),'hue only %.1f'%np.linalg.norm((d.mean(0)-C['film'].mean(0))[1:]))
