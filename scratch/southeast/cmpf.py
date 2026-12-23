# cmpf.py OUT SEC... : film | render side by side, 2 pairs per row
import sys,json,numpy as np,cv2; sys.path.insert(0,'tools'); import video_match as v
SE='/tmp/claude-0/s/948675706019/scratchpad/southeast'; P=json.load(open(SE+'/poses.json')); out=sys.argv[1]; import os
X=json.load(open(SE+'/xcam.json')) if os.path.exists(SE+'/xcam.json') else {}
d=SE+'/cr'; os.makedirs(d,exist_ok=True); e=v.Engine(d,tex=256,frames=2); T=[]
for s in sys.argv[2:]:
    cam=P.get(s) or X[s]; r=e.shot('c'+s,cam); 
    im=np.array(r.rgb)
    im=cv2.resize(im,(800,450)); cv2.imwrite(f'{d}/c{s}.png',im)
    f=None
    if s in P:
        f=cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/all/f_{int(s)//2+1:04d}.jpg') if int(s)%2==0 else None
    if f is not None: f=v.undistort(f,55.5,v.K1); f=cv2.resize(f,(800,450)); im=np.hstack([f,im])
    cv2.putText(im,s,(6,440),0,.8,(0,255,255),2); T.append(im)
e.close(); w=max(t.shape[1] for t in T); T=[np.hstack([t,np.zeros((450,w-t.shape[1],3),np.uint8)]) for t in T]; cv2.imwrite(out,np.vstack(T))
