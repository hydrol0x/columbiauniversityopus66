import ba, itertools, io, contextlib
from ba import *
ba.O[54][1].insert(1,(9,_:=506.5,None,(None,None),(180,None))) if False else None
# prior on the camera's walk: about 1.4 m/s from -112.4 at 36 s
src=open('ba.py').read().replace('(-104.4+1.53*(f-42)))/.8','(-104.6+1.35*(f-42)))/1.5').split("if __name__")[0]
exec(src)
N0[4:9]=[-96.0,-91.6,-86.6,-81.4,-76.8]
import copy; base=copy.deepcopy(O)
def shifted(a,b,c,d):
    for f,s in ((44,a),(50,b),(52,c),(54,d)): O[f]=(base[f][0],[(t[0]+s,)+tuple(t[1:]) for t in base[f][1]])
for combo in ((2,2,2,1),(2,2,1,1),(1,1,1,1),(1,1,1,0),(2,1,1,0),(2,2,2,0)):
    shifted(*combo); print(combo); 
    try: run(free=range(4,13),sig=.7)
    except Exception as e: print(e)
