import sys,numpy as np,cv2; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import filmcam as fc; v=fc.v; import os
os.makedirs(S+'dbg',exist_ok=True); eng=v.Engine('/tmp/dbgair')
for f,s,c in [('drone1',16,[0,-85,62,-90,-8,48,0]),('drone1',24,[0,-290,100,90,-15,48,0]),('drone1',32,[0,-105,62,90,-6,48,0]),('drone1',240,[60,20,70,90,-8,48,0]),('drone2',192,[-150,0,70,0,-8,48,0])]:
    img=fc.pic(f,s); w=eng.shot('n',c); p,q,_=v.match(w.rgb,img); xi,yi=np.clip(p.astype(int),0,[639,359]).T; z=w.z[yi,xi]; g=(z>2)&(z<1500); out=[]
    if g.sum()>30:
        P=v.unproject(p[g],z[g].astype(float),fc.degs(w.cam)); u=q[g]
        for fov in range(34,64,4):
            a=fc.pnp(P,u,float(fov)); out.append((fov,a[1] if a else 0,None if not a else a[0][:5].round(0).tolist()))
    print(f,s,len(p),int(g.sum()),out,flush=True); cv2.imwrite(f'{S}dbg/{f}_{s}.jpg',np.vstack([img,w.rgb]))
eng.close()
