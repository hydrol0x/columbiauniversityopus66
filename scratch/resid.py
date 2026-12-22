from calib2 import *
L=[180/math.tan(math.radians(58)/2),-.10,.015,1]; rows=[]
for s in (96,144,150):
    if s not in use: continue
    c,cam,fr=one(s,L,[*D[s]['cam'][:5],0]); P,uv=D[s]['P'],D[s]['uv']; r=proj(P,cam,L)-uv; n=np.linalg.norm(r,axis=1); print(s,np.round(cam,2),'in %.2f'%fr,'eye',round(cam[2]-hg[s],2)); im=cv2.resize(cv2.imread(S+'all/f_%04d.jpg'%(s//2+1)),(1280,720))
    for a,b,m in zip(uv,r,n):
        if m<45: a2=tuple(int(q*2) for q in a); b2=tuple(int(q*2) for q in a+b); cv2.line(im,a2,b2,(0,255,0) if m<3 else (0,200,255) if m<8 else (0,0,255),1); cv2.circle(im,a2,2,(255,255,0),-1)
    rows.append(im)
cv2.imwrite('R.jpg',np.vstack(rows))
