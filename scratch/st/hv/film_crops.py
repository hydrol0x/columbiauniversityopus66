# undistorted 4K crops of the head from the solved cameras (looks at the film like video_match.py); keeps their pinhole matrices
import sys,json,numpy as np,cv2
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/st'); sys.argv=['x']; import alv as A
import os; os.chdir('/tmp/claude-0/s/948675706019/scratchpad/st/hv'); v=A.v; D={}; A.O=np.array([-.15,-52.645-1.40*.664,45.249+(.68+1.24)*.664])
C=np.array([-.004,1.48,2.55])
for f,s,H,g in (('feb21','248',.62,.55),('kid','206',.62,.75),('tour','256',.62,.6),('tour','266',.75,.6),('tour','234',.75,.6),('tour','240',.62,.6)):
    m=A.img(f,s); c=A.cam(f,s); O=A.O; p=A.proj(C[None],f,s)[0]; d=np.linalg.norm(np.array(c[:3])-O-C); F=1080/np.tan(np.radians(c[5])/2); h=F*H/d/2; k=900/(2*h)
    # 3x4 matrix of the crop
    B=v.basis(c[3],c[4],c[6]); X0=p[0]-h; Y0=p[1]-h; K=np.array([[F*k,0,(1920-X0)*k],[0,F*k,(1080-Y0)*k],[0,0,1]]); R=np.asarray(B).reshape(3,3); t=-R@(np.array(c[:3])-O); M=K@np.c_[R,t]
    q=M@np.r_[C,1]; assert abs(q[0]/q[2]-450)<2 and abs(q[1]/q[2]-450)<2,(q[:2]/q[2])
    w=cv2.warpAffine(m,np.array([[k,0,-X0*k],[0,k,-Y0*k]]),(900,900),flags=cv2.INTER_CUBIC); w=np.clip((w/255.)**g*255,0,255).astype(np.uint8); cv2.imwrite('f_%s%s.png'%(f,s),w); D[f+s]=M.tolist(); print(f,s,'px per m of 4K',round(F/d),'elev',round(float(np.degrees(np.arctan2(C[2]-(c[2]-O[2]),np.hypot(C[0]-c[0]+O[0],C[1]-c[1]+O[1])))),1))
json.dump(D,open('cams.json','w'))
a=[cv2.imread('f_%s.png'%n) for n in D]; cv2.imwrite('films.jpg',np.vstack([np.hstack(a[:3]),np.hstack(a[3:])]),[1,90])
