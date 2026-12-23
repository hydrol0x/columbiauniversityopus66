# rr.py OUTDIR SEC... : render poses.json cameras; keep colour, depth, ids
import sys,json,numpy as np,cv2; sys.path.insert(0,'tools'); import video_match as v
SE='/tmp/claude-0/s/948675706019/scratchpad/southeast'; P=json.load(open(SE+'/poses.json')); d=sys.argv[1]
e=v.Engine(d,tex=256,frames=2)
for s in sys.argv[2:]:
    r=e.shot('r'+s,P[s]); np.savez_compressed(f'{d}/r{s}.npz',z=r.z,id=r.id,cam=np.array(P[s])); 
e.close()
