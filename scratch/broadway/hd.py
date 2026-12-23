import sys,laspy,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); from frame import *
for n in sys.argv[1:]:
    with laspy.open(n) as l:
        h=l.header; c=[sp2loc(np.array([h.mins[0],h.maxs[0]]),np.array([h.mins[1],h.mins[1]])),sp2loc(np.array([h.mins[0],h.maxs[0]]),np.array([h.maxs[1],h.maxs[1]]))]; print(n,h.point_count,[np.round(q).tolist() for p in c for q in p])
