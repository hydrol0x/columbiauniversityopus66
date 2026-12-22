"""cmp.py OUT.jpg W H film:sec:u:v[:zoom] ... -- DIR [DIR2]: rows of film | DIR | DIR2 at the same cut-out"""
import sys,cv2,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F,os
a=sys.argv[1:]; k=a.index('--'); D=a[k+1:]; out,W,H=a[0],int(a[1]),int(a[2]); R=[]
for q in a[3:k]:
    p=q.split(':'); f,s=p[0],p[1]; u,v=float(p[2]),float(p[3]); z=float(p[4]) if len(p)>4 else 1; F.lens(f); c=f'{S}softedge/film/{f}_{int(s):04d}.jpg'
    if not os.path.exists(c): os.makedirs(os.path.dirname(c),exist_ok=True); cv2.imwrite(c,F.film(f,str(int(s)//2*2)),[1,95])
    row=[]
    for i,g in enumerate([c]+[f'{d}/{f}_{int(s):04d}.jpg' for d in D]):
        im=cv2.imread(g)
        if im is None: row.append(np.zeros((H,W,3),np.uint8)); continue
        w,h=int(W/z),int(H/z); x=int(min(max(0,u-w/2),3840-w)); y=int(min(max(0,v-h/2),2160-h)); t=cv2.resize(im[y:y+h,x:x+w],(W,H),interpolation=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC); lab=q if i==0 else os.path.basename(D[i-1]); cv2.putText(t,lab,(6,20),0,.55,(0,0,0),3); cv2.putText(t,lab,(6,20),0,.55,(0,255,255),1); row.append(t)
    R.append(np.hstack(row))
cv2.imwrite(out,np.vstack(R),[1,92])
