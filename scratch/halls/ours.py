"""ours.py VIEW OUTDIR : our picture of a view plus depth, kept as npz for picking (o.npz)"""
import sys,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F, video_match as v
__import__("os").makedirs(sys.argv[2],exist_ok=True); f,s=F.view(sys.argv[1]); c=F.poses(f)[s]; F.size(3840,2160); e=v.Engine('/tmp/ours%d'%__import__('os').getpid(),tex=1024,frames=4); r=e.shot('s',c,'overcast'); e.close()
cv2.imwrite(sys.argv[2]+'/ours.jpg',r.rgb,[1,93]); np.save(sys.argv[2]+'/z.npy',r.z.astype(np.float32)); json.dump(list(c[:7]),open(sys.argv[2]+'/cam.json','w')); print('ok',r.rgb.shape)
