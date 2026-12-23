import refit,b4,json,numpy as np,io,contextlib,sys
v=b4.v; P0=v.project; f=lambda z: np.where(z<60.62,60.62+(z-60.62)*1.0153,z)
def pj(P,c):
    P=np.array(P,float).copy(); P[:,2]=f(P[:,2]); return P0(P,c)
v.project=pj
M=dict(refit.M); M['W']=-12.73
def run(ks,**k):
    q=dict(M); q.update(k); g=io.StringIO()
    with contextlib.redirect_stdout(g): out=refit.refit(q,ks)
    return out,[l.split('rms')[1] for l in g.getvalue().splitlines()]
