# rect.py OUT ppm  SEC SIDE plane a0 a1 z0 z1 [...]: elevation views. SIDE N/S: plane is y, a is x; W/E: plane is x, a is y. drawn as seen from outside, 0.5 m grid labelled in world coordinates
import sys,json,cv2,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/buell/poses_b.json')); out=sys.argv[1]; ppm=float(sys.argv[2]); A=sys.argv[3:]; ims=[]
for i in range(0,len(A),7):
    s,side=A[i],A[i+1]; pl,a0,a1,z0,z1=map(float,A[i+2:i+7]); im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)); w,h=int((a1-a0)*ppm),int((z1-z0)*ppm); fl=side in 'NW'
    j,k=np.meshgrid(np.arange(w),np.arange(h)); a=(a1-(j+.5)/ppm) if fl else a0+(j+.5)/ppm; z=z1-(k+.5)/ppm; Q=np.stack([a,np.full_like(a,pl),z],-1) if side in 'NS' else np.stack([np.full_like(a,pl),a,z],-1); q,d=v.project(Q.reshape(-1,3),P[s],v.K1); q=q.reshape(h,w,2).astype(np.float32); o=cv2.remap(im,q[...,0]-.5,q[...,1]-.5,cv2.INTER_CUBIC); o=(255*(o/255.)**.8).astype(np.uint8)
    for g in np.arange(np.ceil(a0*2)/2,a1,.5): x=int((a1-g if fl else g-a0)*ppm); t=abs(g-round(g))<.01; cv2.line(o,(x,0),(x,h),(0,220,220) if t else (90,150,90),1); t and cv2.putText(o,'%g'%g,(x+2,11),0,.38,(0,255,0),1)
    for g in np.arange(np.ceil(z0*2)/2,z1,.5): y=int((z1-g)*ppm); t=abs(g-round(g))<.01; cv2.line(o,(0,y),(w,y),(0,220,220) if t else (90,150,90),1); t and cv2.putText(o,'%g'%g,(2,y-2),0,.38,(0,255,0),1)
    cv2.putText(o,s+side,(60,30),0,.7,(0,0,255),2); ims.append(o)
W=max(o.shape[1] for o in ims); cv2.imwrite(out,np.vstack([cv2.copyMakeBorder(o,0,6,0,W-o.shape[1],cv2.BORDER_CONSTANT) for o in ims]))
