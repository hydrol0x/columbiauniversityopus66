import sys,cv2,json,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def med(i,c,r,z):
    x0,y0,x1,y1=r; X,Y=np.meshgrid(np.linspace(x0,x1,60),np.linspace(y0,y1,60)); uv,d=v.project(np.stack([X.ravel(),Y.ravel(),np.full(3600,z)],1),c); uv=np.asarray(uv); ok=(np.asarray(d)>.5)&(uv[:,0]>5)&(uv[:,0]<3834)&(uv[:,1]>5)&(uv[:,1]<2154)
    if ok.sum()<400: return None
    p=uv[ok].astype(int); return np.median(i[p[:,1],p[:,0]].reshape(-1,3),0)[::-1]
P={}
for f in ('tour','kid','oct23','drone1','drone2'):
    for s in F.poses(f): 
        F.lens(f); F.size(3840,2160); c=F.cam(f,s)
        if not(-75<c[0]<0 and 125<c[1]<185) and f in('tour','kid','oct23'): continue
        uv,d=v.project(np.array([[-39.,148,47],[-34.9,145,47]]),c); uv=np.asarray(uv)
        if (np.asarray(d)>1).all() and (uv[:,0]>0).all() and (uv[:,0]<3840).all() and (uv[:,1]>0).all() and (uv[:,1]<2160).all(): P.setdefault(f,[]).append(s)
for f,l in P.items():
    print(f,l)
    for s in l[::max(1,len(l)//6)]:
        i=F.film(f,s); c=F.cam(f,s); a=med(i,c,(-40.8,146.8,-37.8,149),47.0); b=med(i,c,(-36,143.3,-34.0,145.5),47.0)
        if a is not None and b is not None: print('  ',s,'deck',a,'slab',b,'linear ratio',(lin(a/255)/lin(b/255)).round(2))
