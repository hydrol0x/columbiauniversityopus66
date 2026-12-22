import bdbg as b,numpy as np
Q=b.wall('M_LIMESTONE',ch=62,h=12,w=40); c=b.shade(None,Q,(0,-7.,3.),90,6,w=160,h=90,ss=1); g=b.G
for t in g: print(t[45,80],np.isnan(t).mean())
E_,rows,d,kb=b.world(None); print(len(rows),E_['M_LIMESTONE'],rows[E_['M_LIMESTONE']],E_['M_MARBLE'],rows[E_['M_MARBLE']],E_.get('M_STEP'),rows[-1],E_.get('M_COUNT'),b.ctx.error)
