# see.py OUT n W  x,y,yaw,KIND[,film] ...   best n solved views of each place, with the bench box drawn
from place import *; import cv2
o,n,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); H=int(W*.62); R=[]
for q in sys.argv[4:]:
    p=q.split(','); x,y,yaw=map(float,p[:3]); dim=KIND[p[3]]; only=p[4] if len(p)>4 else None; z=gz(x,y); C=[]
    for (f,s),(c,L,g) in FR.items():
        if f[0]=='d' or (only and f!=only): continue
        d=math.hypot(c[0]-x,c[1]-y)
        if d>40 or d<1.5: continue
        bb=boxof((x,y,z,yaw),c,L,dim)
        if bb is None: continue
        b=bb[0]; cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
        if not(100<cx<3740 and 100<cy<2060): continue
        hit=any(abs((k[1]+k[3])/2-cx)<.5*max(b[2]-b[0],80) and abs((k[2]+k[4])/2-cy)<max(b[3]-b[1],80) for k in g)
        C.append(((b[2]-b[0])*(1.6 if hit else 1)*min(1,(2160-b[1])/(b[3]-b[1]+1)),f,s,b,d,hit))
    C.sort(key=lambda t:-t[0]); U=[]
    for c in C:
        if all(c[1]!=u[1] or abs(c[2]-u[2])>4 for u in U): U.append(c)
        if len(U)==n: break
    T=[]
    for sc,f,s,b,d,hit in U:
        im=cv2.imread(f'{S}refvid/{f}/f_{s//2+1:04d}.jpg'); k0=im.shape[1]/3840; w=max((b[2]-b[0])*1.8,(b[3]-b[1])*1.8/.62,200); a=W/w; cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2; M=np.float32([[a/k0,0,W/2-cx*a],[0,a/k0,H/2-cy*a]]); t=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA if a<1 else cv2.INTER_CUBIC)
        c,L,_=FR[f,s]; uv,_d=proj(corners(x,y,z,yaw,*dim),c,L); P=[(int(u*a+W/2-cx*a),int(v_*a+H/2-cy*a)) for u,v_ in uv]
        for i,j in((0,3),(3,9),(9,6),(6,0),(0,2),(3,5),(6,8),(9,11),(2,5),(5,11),(11,8),(8,2)): cv2.line(t,P[i],P[j],(0,255,0),1)
        lab=f'{q} {f}:{s}:{int(cx)}:{int(cy)}:{int(w)} d{d:.0f}{"*" if hit else ""}'; cv2.putText(t,lab,(4,13),0,.42,(0,0,0),3); cv2.putText(t,lab,(4,13),0,.42,(0,255,255),1); T.append(t)
    while len(T)<n: T.append(np.zeros((H,W,3),np.uint8))
    R.append(np.hstack(T))
cv2.imwrite(o,np.vstack(R),[1,90])
