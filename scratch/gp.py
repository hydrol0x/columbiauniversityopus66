# world points under pixels of our own render at a solved second (undistorted view -> uses engine depth)
import sys,json,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v, cv2
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/poses_pool.json')); eng=v.Engine('/tmp/claude-0/s/948675706019/scratchpad/gw',tex=512,frames=6)
for s in sys.argv[1:]:
    w=eng.shot('s'+s,P[s]); np.save(f'/tmp/claude-0/s/948675706019/scratchpad/gw/z{s}.npy',w.z); 
    im=cv2.cvtColor(np.ascontiguousarray(w.rgb),cv2.COLOR_RGB2BGR) if w.rgb.shape[-1]==3 else w.rgb; u=v.undistort(cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/all/f_{int(s)//2+1:04d}.jpg'),v.FOV,v.K1)
    def grid(i):
        i=cv2.resize(i,(1280,720),interpolation=cv2.INTER_LANCZOS4)
        for x in range(0,640,20): cv2.line(i,(x*2,0),(x*2,14 if x%100==0 else 6),(0,255,255),1)
        for y in range(0,360,20): cv2.line(i,(0,y*2),(14 if y%100==0 else 6,y*2),(0,255,255),1)
        return i
    cv2.imwrite(f'/tmp/claude-0/s/948675706019/scratchpad/gw/p{s}.jpg',np.vstack([grid(u),grid(im)]))
eng.close()
