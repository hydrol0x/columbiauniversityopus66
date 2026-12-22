import sys,json,numpy as np,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
z=np.load(S+'refvid/index.npz'); ss,X=list(z['tour_s']),z['tour_x']; P=F.poses('tour'); cache={}
def film(s):
    if s not in cache:
        if len(cache)>2: cache.clear()
        F.lens('tour'); cache[s]=F.film('tour',str(s))
    F.lens('tour'); F.size(3840,2160); return cache[s]
def rect(s,U,V,M=1.2,mm=1.5,ar=.6):
    img=film(s); c=P[str(s)]; x=X[ss.index(s)]; i,j=min(88,max(1,int(V/24))),min(158,max(1,int(U/24))); p=x[i,j].astype(float); w=x[i-1:i+2,j-1:j+2].reshape(-1,3).astype(float); w=w[np.isfinite(w).all(1)]; w=w[np.linalg.norm(w-p,axis=1)<.6]
    n=np.linalg.svd(w-w.mean(0))[2][2]; n[2]=0 if abs(n[2])<.2 else n[2]; n/=np.linalg.norm(n); cc=np.array(c[:3]); n*=np.sign(n@(cc-p)); up=np.array([0,0,1.]); y=up-n*n[2]; y/=np.linalg.norm(y); xx=np.cross(y,n)
    W=int(M*1000/mm); H=int(W*ar); g=np.stack(np.meshgrid((np.arange(W)-W/2)*mm/1000,(H/2-np.arange(H))*mm/1000),-1).reshape(-1,2); q=p+g[:,:1]*xx+g[:,1:]*y; uv,_=v.project(q,c); m=(uv.reshape(H,W,2)-.5).astype(np.float32)
    return cv2.remap(img,m[...,0],m[...,1],cv2.INTER_CUBIC),v.focal(c[5])/np.linalg.norm(p-cc),p,n
if __name__=='__main__':
    C=json.load(open(S+'texbrick/f4/cand.json')); names=sys.argv[1:] or list(C)
    for nm in names:
        rs=[]
        for pp,s,U,V in C[nm]:
            try: a,px,p,n=rect(s,U,V,1.5,2.5)
            except Exception as e: continue
            lin=(a.reshape(-1,3).mean(0)/255)**2.2; lab=f'{s} {U} {V} {pp:.0f}px'; cv2.putText(a,lab,(6,20),0,.6,(0,0,0),4); cv2.putText(a,lab,(6,20),0,.6,(0,255,255),1); rs.append(a)
        rs=rs[:36]; k=6
        if not rs: print('none',nm); continue
        while len(rs)%k: rs.append(np.zeros_like(rs[0]))
        im=np.vstack([np.hstack(rs[i:i+k]) for i in range(0,len(rs),k)]); im=cv2.resize(im,None,fx=.52,fy=.52,interpolation=cv2.INTER_AREA); cv2.imwrite(S+f'texbrick/f4/sel_{nm}.jpg',im,[1,85]); print(nm,im.shape,flush=True)
