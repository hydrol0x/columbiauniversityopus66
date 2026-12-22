import bench as b,numpy as np
Q,cam,y,p=b.wall(ch=87,h=9),(0,-9,3.0),90,0
for rev in (b.OLD,None):
    c=b.shade(rev,Q,cam,y,p,w=640,h=360,ss=3).mean(-1); mm=2*9*np.tan(np.radians(27.75))/640*1000; s=np.log(c)
    r=s.mean(1); out=[]
    for k in range(8,352):
        v=r[k-1:k+2]
        if r[k]==r[k-3:k+4].min():
            bg=np.r_[r[k-7:k-3],r[k+4:k+8]].mean(); d=1-np.exp(r[k-3:k+4]-bg)
            if d.max()>.008: out.append((round(d.max(),3),round(d.sum()*mm,1)))
    g=c[40:320,40:600]; import cv2; G=cv2.GaussianBlur(g,(0,0),1.); print('old' if rev else 'new','mm/px',round(mm,1),'horizontal joints (depth, equivalent black mm):',out,'contrast',[round(float((cv2.GaussianBlur(g,(0,0),a)-cv2.GaussianBlur(g,(0,0),2*a)).std()/g.mean()),4) for a in (.7,1.5,3,6,12)])
