import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import probe as P, cv2, numpy as np
S=P.S
for k in (20462,20480,10070,10056,20180,20104,10162,20550):
    z=np.load(S+f'fulld/{k}.npz')['id']; i=cv2.imread(S+f'fulld/{k}.jpg'); a,b=P.lin(i[:,:640]),P.lin(i[:,640:]); m=z[...,0].astype(int)-1; nz=z[...,3]/127.5-1; u=m.astype(np.uint8); ok=cv2.erode(u,np.ones((5,5)))==cv2.dilate(u,np.ones((5,5)))
    print(k)
    for n,up in (('HERRINGBONE',1),('PLAZABRICK',1),('HEX',1),('LAWN',1),('SLAB',1),('LIMESTONE',0),('BRICK_HALL',0),('BRICK_CHAPEL',0)):
        t=ok&(m==P.names.index(n))&((nz>.7) if up else (abs(nz)<.3))
        if t.sum()>300: x,y=np.median(a[t],0),np.median(b[t],0); print('   %-13s n%6d film %s  ours %s  ratio %s'%(n,t.sum(),x.round(3),y.round(3),(y/x).round(2)))
