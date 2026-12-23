import cv2,sys,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v, json
import post as p
O=[]
for a in sys.argv[2:]:
    raw=a[0]=='r'; s,u0,v0,u1,v1=a.lstrip('r').split(','); f=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)); fov=p.P[s][5] if s in p.P else 55.5; f=f if raw else v.undistort(f,fov,v.K1)
    foot=np.array([float(u0),float(v0)]); tip=np.array([float(u1),float(v1)]); d=tip-foot; L=np.hypot(*d); k=1000/L; e=-d/L; n=np.array([-e[1],e[0]])*-1; n=np.array([e[1],-e[0]])
    M=np.float32([[k*n[0],k*n[1],110-k*(n@tip)],[k*e[0],k*e[1],40-k*(e@tip)]]); im=cv2.warpAffine(f,M,(220,1080),flags=cv2.INTER_CUBIC); cv2.putText(im,s,(4,1070),0,.7,(0,255,255),2)
    for y in range(0,11): cv2.line(im,(0,40+y*100),(12,40+y*100),(0,255,255),1)
    O.append(im)
cv2.imwrite(sys.argv[1],np.hstack(O),[1,92])
