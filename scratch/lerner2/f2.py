# film.py with the private cameras x_*.json on top
import sys,glob,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F   # film.py calls video_match (rented machine)
o=F.poses
def poses(f):
    P=dict(o(f))
    for p in sorted(glob.glob(S+f'lerner2/x_{f}_*.json')): P.update(json.load(open(p)))
    return P
F.poses=poses
if __name__=='__main__': F.main(sys.argv[1:])
