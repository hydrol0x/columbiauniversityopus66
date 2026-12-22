from solve import *
import json
C=json.load(open('poses_dodge.json')); c=C['2176']; cam=[*c[:5],c[6]]
for x in np.arange(-112,-54,2.0):
    uv,_=project([[x,-88.82,45]],cam); print(round(x,1),uv[0].round(1),end='  ')
print()
from scipy.optimize import brentq
def inv(cam,u,z=45): return brentq(lambda x: project([[x,-88.82,z]],cam)[0][0][0]-u,-116,-50)
print([ (u,round(inv(cam,u),2)) for u in (187,250,286,319,345,365,381,391,410,418.5)])
