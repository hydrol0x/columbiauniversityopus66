# film.py with my own extra cameras (compsci/cams.json); drives morningside through video_match
import sys,json,os
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F
C=json.load(open(S+'compsci/cams.json')); F.LENS.setdefault('oct23',[34.5,0.,0.]); _p=F.poses
def poses(f):
    P=dict(_p(f)); P.update({k.split(':')[1]:c for k,c in C.items() if k.split(':')[0]==f}); return P
F.poses=poses
if __name__=='__main__': F.main(sys.argv[1:])
