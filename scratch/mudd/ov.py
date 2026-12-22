# ov.py OUT SEC... : footage | outline of own raster over footage | own raster
import sys,json,os,subprocess,cv2,numpy as np
sys.path.insert(0,'tools'); import video_match as V
O='/tmp/claude-0/s/948675706019/scratchpad/mudd/'; K=json.load(open(os.environ['POSES'])); r=[]
for s in sys.argv[2:]:
    c=K[s]; subprocess.run([O+'ras',O+'tris.bin',O+'r.ppm','1280','720']+[str(q) for q in c],check=True); m=cv2.imread(O+'r.ppm'); u=cv2.resize(V.undistort(cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)),V.FOV,V.K1),(1280,720),interpolation=cv2.INTER_CUBIC)
    e=cv2.Canny(m,60,140)>0; o=u.copy(); o[e]=(0,255,255); cv2.putText(o,s,(8,30),0,1,(0,0,255),2); r.append(np.hstack([o,m]))
cv2.imwrite(sys.argv[1],np.vstack(r))
