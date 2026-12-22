import sys,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import filmcam as fc, json, cv2; v=fc.v
c=json.load(open(S+'refvid/tour.poses.json'))['68']; eng=v.Engine('/tmp/dbg1'); img=fc.flat('tour',68); w=eng.shot('p',c,v.light(68)); print(w.rgb.shape,w.rgb.mean(),w.z.min(),w.z.max(),np.unique(w.id[...,0])[:20],img.shape,img.mean())
print(w.rgb.dtype,w.rgb.min(),w.rgb.max(),v.W,v.H,img.dtype); cv2.imwrite(S+"edge/dbg.jpg",np.hstack([w.rgb,img]))
import traceback
try: print(len(v._match(w.rgb,img)[0]))
except Exception: traceback.print_exc()
eng.close()
