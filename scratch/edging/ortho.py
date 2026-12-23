"""ortho.py OUT.jpg x0 y0 x1 y1 PPM FILMS(comma) [MINPX [DZ [ONLY]]]: plan view of the ground from the films, best pixel wins. Heights from gz.npy (model ground)"""
# runs on the rented machine: video_match
import sys,os,json,numpy as np,cv2,re
a=sys.argv[1:]; sys.argv=['x']
S='/tmp/claude-0/s/948675706019/scratchpad/'; exec(open(S+'film.py').read().split("\ndef main(")[0])
out=a[0]; x0,y0,x1,y1,ppm=map(float,a[1:6]); films=a[6].split(','); minpx=float(a[7]) if len(a)>7 else 8; dz=float(a[8]) if len(a)>8 else 0
only=set(a[9].split(',')) if len(a)>9 else None
Z=np.load(S+'edging/gz.npy'); w,h=int((x1-x0)*ppm),int((y1-y0)*ppm)
gx,gy=np.meshgrid(x0+(np.arange(w)+.5)/ppm,y1-(np.arange(h)+.5)/ppm)
gz=cv2.remap(Z,((gx+320)/.25).astype(np.float32),((gy+330)/.25).astype(np.float32),cv2.INTER_LINEAR).astype(float)+dz
bad=gz<20
P=np.stack([gx,gy,gz],-1).reshape(-1,3); best_=np.zeros(w*h); img=np.zeros((h*w,3),np.uint8)
idx=np.load(S+'refvid/index.npz'); cand=[]
for f in films:
    PO=poses(f)
    if f+'_s' not in idx:
        lens(f); size(3840,2160)
        for s,c in PO.items():
            if only and f'{f}:{s}' not in only: continue
            uv,d=v.project(np.array([[x0+(x1-x0)*i/8,y0+(y1-y0)*j/8,42.] for i in range(9) for j in range(9)]),c); k=((d>1)&(uv[:,0]>0)&(uv[:,0]<3840)&(uv[:,1]>0)&(uv[:,1]<2160)).sum()
            if k: cand.append((f,int(s),-1,c,k))
        continue
    ss,X=idx[f+'_s'],idx[f+'_x']
    for i,s in enumerate(ss):
        c=PO.get(str(s))
        if c is None or (only and f'{f}:{s}' not in only): continue
        r=math.hypot(c[0]-min(max(c[0],x0),x1),c[1]-min(max(c[1],y0),y1))
        if r>400: continue
        k=(X[i,...,0]>x0)&(X[i,...,0]<x1)&(X[i,...,1]>y0)&(X[i,...,1]<y1)
        if k.sum()<4: continue
        cand.append((f,s,i,c,k.sum()))
SUB=4; gs=P.reshape(h,w,3)[::SUB,::SUB].reshape(-1,3)
def q(P,c):
    uv,d=v.project(P,c); D=P-np.array(c[:3]); r=np.linalg.norm(D,axis=1); sn=np.abs(D[:,2])/r; return uv,d,v.focal(c[5])/r*np.sqrt(sn),r
sc=[]
for f,s,i,c,k in cand:
    lens(f); size(3840,2160); uv,d,g,r=q(gs,c); m=(d>.5)&(uv[:,0]>10)&(uv[:,0]<3830)&(uv[:,1]>10)&(uv[:,1]<2150)&(g>minpx); sc.append(np.where(m,g,0))
order=np.argsort([-t.sum() for t in sc]); keep=[]; B=np.zeros(len(gs))
for j in order:
    gain=np.maximum(sc[j]-B*1.15,0)*(B<ppm*1.5)
    if (gain>0).mean()>.01: keep.append(j); B=np.maximum(B,sc[j])
    if len(keep)>=50: break
print(len(cand),'candidates; using',' '.join(f'{cand[j][0]}:{cand[j][1]}' for j in keep))
for j in keep:
    f,s,i,c,k=cand[j]; im=film(f,s); lens(f); size(3840,2160); uv,d,g,r=q(P,c)
    m=(d>.5)&(uv[:,0]>10)&(uv[:,0]<3830)&(uv[:,1]>10)&(uv[:,1]<2150)&(g>minpx)&(g>best_*1.1)
    ui,vi=np.clip((uv[:,0]/24),0,159).astype(int),np.clip(uv[:,1]/24,0,89).astype(int)
    if i>=0: X=idx[f+'_x'][i]; dd=np.nan_to_num(np.linalg.norm(X-np.array(c[:3]),axis=-1),nan=9e9); dm=cv2.dilate(dd.astype(np.float32),np.ones((3,3)))[vi,ui]; m&=dm>r*.95-.5
    col=cv2.remap(im,uv[:,0].reshape(h,w).astype(np.float32)-.5,uv[:,1].reshape(h,w).astype(np.float32)-.5,cv2.INTER_LINEAR).reshape(-1,3); img[m]=col[m]; best_[m]=g[m]
img=img.reshape(h,w,3).copy(); img[bad]=0; st=1 if (x1-x0)<=12 else 5 if (x1-x0)<=60 else 10
for g in range(int(x0//st)*st,int(x1)+1,st): u=int((g-x0)*ppm); cv2.line(img,(u,0),(u,8),(0,255,255),2); cv2.putText(img,str(g),(u+3,16),0,.5,(0,255,0),1)
for g in range(int(y0//st)*st,int(y1)+1,st): u=int((y1-g)*ppm); cv2.line(img,(0,u),(8,u),(0,255,255),2); cv2.putText(img,str(g),(10,u+5),0,.5,(0,255,0),1)
cv2.imwrite(out,img,[1,93]); print(out,w,h,'covered',(best_>0).mean().round(2),'median px/m',np.median(best_[best_>0]).round(0) if (best_>0).any() else 0)
