"""summer.py OUT.npy: summer, clear, golden and overcast views of lawns, near and far (video_match, morningside)"""
import sys,numpy as np,cv2; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F
F.v.FOV,F.v.K1,F.v.K2=55.5,0,0; F.size(960,540); e=F.v.Engine('/tmp/summer%d'%__import__('os').getpid(),tex=1024,frames=10); o=[]
for p in('summer','clear','golden','overcast'):
    for c in((-41,-107,43.4,-35,-18),(0,-116,43.6,-88,-7),(30,-150,43,120,-10)): o.append(e.shot('s',[*c,55.5,0],p).rgb.copy())
e.close(); np.save(sys.argv[1],np.array(o)); cv2.imwrite(sys.argv[1][:-4]+'.jpg',np.vstack([np.hstack(o[i:i+3]) for i in range(0,12,3)]),[1,90])
