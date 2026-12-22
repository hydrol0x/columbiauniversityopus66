from calib2 import *
from multiprocessing import Pool
use=[96,144,146,150]
def J(j):
    v,k1,k2=j; L=[180/math.tan(math.radians(v)/2),k1,k2,1]; R=[one(s,L,[*D[s]['cam'][:5],0]) for s in use]; c=R[3][1]; g=np.array([[3.9,-130.3,40.95],[-4.6,-130.3,40.95]]); p=proj(g,c,L); return j,R,c,p
with Pool(4) as p:
    for j,R,c,q in p.imap(J,[(v,a,b) for v in (55,56,57) for a,b in ((-.06,0),(-.10,.015),(-.14,.03),(-.18,.04))]): print(j,'cost %.2f'%np.mean([r[0] for r in R]),' '.join('%.2f'%r[2] for r in R),'150 at y %.1f z %.2f'%(c[1],c[2]),'lawn corners',np.round(q).tolist(),'want [[235,277],[440,277]]',flush=True)
