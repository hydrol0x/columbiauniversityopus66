import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import probe as P, numpy as np, cv2, os, json, glob
S=P.S; T={int(float(k)):x for k,x in json.load(open(S+'poses_pool.json')).items()}; n=sys.argv[1]
for p in sorted(glob.glob(S+'full3/????.npz')):
    k=int(p[-8:-4]); z=np.load(p); w=type('w',(),{})(); w.id=z['id']; i=cv2.imread(p[:-3]+'jpg'); w.rgb=i[:,640:]; c=T[k]; b=P.bins(i[:,:640],w,[n],c)
    if not b: continue
    m=w.id[...,0].astype(int)-1; t=(m==P.names.index(n))&(w.id[...,3]/127.5-1>.7); d=z['z'].astype(float)/50; y,x=np.nonzero(t); f=180/np.tan(np.radians(c[5])/2); D=np.stack([(x-320)/f,(y-180)/f,np.ones(len(x))],-1)@P.v.basis(c[3],c[4],c[6] if len(c)>6 else 0); X=np.array(c[:3])+D*d[y,x][:,None]
    print(k,int(t.sum()),{j:round(float(v[0]),2) for (q,j),v in b.items()},'centre',np.median(X,0).round(1))
