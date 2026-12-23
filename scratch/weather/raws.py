import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F,cv2,numpy as np
# OUT cols H VIEW,u,v,w,h ...   film crops scaled to height H
o,n,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); im=[]
for q in sys.argv[4:]:
    a=q.split(','); f,s=a[0].split(':'); s=str(int(s)//2*2); F.lens(f); u=F.film(f,s); U,V,w,h=map(int,a[1:5]); x,y=min(max(0,U-w//2),3840-w),min(max(0,V-h//2),2160-h); i=u[y:y+h,x:x+w]; i=cv2.resize(i,(w*H//h,H),interpolation=cv2.INTER_AREA if h>H else cv2.INTER_CUBIC); cv2.putText(i,a[0],(6,24),0,.7,(0,255,255),2); im.append(i)
rows=[np.hstack(im[k:k+n]) for k in range(0,len(im),n)]; W=max(r.shape[1] for r in rows); cv2.imwrite(o,np.vstack([np.pad(r,((0,6),(0,W-r.shape[1]),(0,0))) for r in rows]),[1,90])
