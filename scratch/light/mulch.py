import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('region.py').read().split("N=names;")[0])
V=[]
for s,bf in((1300,[(520,325,560,350)]),(66,[]),(1296,[])):
    pa=S+'d8/%04d.npz'%s
    if not os.path.exists(pa): continue
    d=load(pa); f=d['film']; cv2.imwrite('mul%d.jpg'%s,cv2.resize(np.hstack([f[200:],d['rgb'][200:]]),None,fx=1.5,fy=1.5))
    k=cv2.erode((d['id'].astype(int)==names.index('MULCH')).astype(np.uint8),np.ones((3,3)))>0; k&=(d['z']<25)
    for (x0,y0,x1,y1) in bf:
        t=np.median(f[y0:y1,x0:x1].reshape(-1,3),0); fk=np.broadcast_to(t[None,None],(360,640,3)).astype(float); q,a,o=factor(d,k,fk); print(s,'film',a,'ours',o.round(),'factor',np.exp(q-fe[s]).round(2))
