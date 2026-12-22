# rr.py TAG item...   item = SEC (solved frame, picture above render) or name=x,y,z,yaw,pitch,fov[,roll[,preset]]  -> v_TAG_item.jpg
import sys,time,cv2,numpy as np
from pj import vm,P,pic
vm.W,vm.H=960,540; tag=sys.argv[1]; t=time.time(); e=vm.Engine('/tmp/claude-0/s/948675706019/scratchpad/johnjay/vmw',tex=512,frames=int(__import__("os").environ.get("FR","4")))
for it in sys.argv[2:]:
    if '=' in it:
        n,v=it.split('='); q=v.split(','); pre=q[7] if len(q)>7 else 'overcast'; cam=[float(x) for x in q[:7]]; cam+=[0.]*(7-len(cam)); w=e.shot('s',cam,pre); out=w.rgb
    else:
        n=it; w=e.shot('s',list(P[it]),'overcast'); vm.W,vm.H=640,360; u=vm.undistort(pic(it),vm.FOV,vm.K1); vm.W,vm.H=960,540; out=np.vstack([cv2.resize(u,(960,540),interpolation=cv2.INTER_CUBIC),w.rgb])
    cv2.imwrite(f'v_{tag}_{n}.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,93]); print(n,'%.0fs'%(time.time()-t),flush=True)
e.close()
