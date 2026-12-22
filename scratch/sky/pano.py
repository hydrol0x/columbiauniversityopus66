import pickle,numpy as np,cv2
rows=pickle.load(open('/tmp/claude-0/s/948675706019/scratchpad/sky/rows.pkl','rb'))
bands=[(0,24),(90,270),(270,450),(700,990),(1000,1250),(1300,1600),(1700,1960),(2170,2320)]
W,H=1440,180  # 0.25 deg/px, el 0..45
out=[]
for a,b in bands:
    acc=np.zeros((H,W,3)); w=np.zeros((H,W))
    for n,m,u,r,az,el in rows:
        if not a<=n<b: continue
        x=((-az[m]%360)/360*W).astype(int)%W; y=(H-1-el[m]*4).astype(int); k=(y>=0)&(y<H)
        c=u[m][k]; ww=1.0
        np.add.at(acc,(y[k],x[k]),c); np.add.at(w,(y[k],x[k]),1)
    g=cv2.GaussianBlur(np.dstack([acc,w]),(0,0),1.2); p=g[...,:3]/np.maximum(g[...,3:],1e-6); p[g[...,3]<.02]=40
    im=p.clip(0,255).astype(np.uint8).copy(); cv2.putText(im,f'{a}-{b}s  x: compass turning right from +x(E) ; E S W N',(4,12),0,.4,(255,60,0),1); out.append(im)
cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/sky/film_pano.png',np.vstack(out)[:,:,::-1])
