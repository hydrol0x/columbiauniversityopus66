# frames OUT SECS: solved tour frames with linear light, mirror colour, own light, normal, depth and the undistorted film beside them (640 x 360)
import sys,os,json,numpy as np,cv2
sys.path.insert(0,'tools'); os.environ['MEASURE']='2'; import video_match as v
out,secs=sys.argv[1],sys.argv[2].split(','); v.W,v.H=640,360; os.makedirs(out,exist_ok=True); P=json.load(open(os.environ['CAMS'])); e=v.Engine('/tmp/gf%d'%os.getpid(),tex=512,frames=12)
for s in secs:
    if s not in P: continue
    v.W,v.H=640,360; w=e.shot('s',P[s],v.light(s)); q=np.fromfile(e.out+'/s.lin','<f4'); p=q[1:].reshape(360,640,12)[::-1]
    v.W,v.H=1920,1080; f=v.undistort(cv2.resize(cv2.imread(os.environ['FILM']+'/f_%04d.jpg'%(int(s)//2+1)),(1920,1080),interpolation=cv2.INTER_AREA),v.FOV,v.K1)
    np.savez_compressed('%s/%04d.npz'%(out,int(s)),lum=q[0],hdr=p[...,:3].astype(np.float16),alb=p[...,3:6].astype(np.float16),emit=p[...,7:10].astype(np.float16),id=w.id,z=w.z,rgb=w.rgb,cam=w.cam,film=cv2.resize(f,(640,360),interpolation=cv2.INTER_AREA))
e.close()
