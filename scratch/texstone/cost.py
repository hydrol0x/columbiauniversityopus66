import bench as b,time,numpy as np
ctx=b.ctx
of=b.moderngl.VertexArray.render; q=ctx.query(time=True)
def rr(self,*a,**k):
    with q: of(self,*a,**k)
    ctx.finish()
b.moderngl.VertexArray.render=rr
for nm in ('miller','near','stepn','clean'):
    T={b.OLD:[],None:[]}
    for i in range(3):
        for rev in T:
            Q,cam,y,p=b.S_[nm](rev)
            for j in range(6):
                b.shade(rev,Q,cam,y,p,w=960,h=540,ss=1)
                if j>1: T[rev].append(q.elapsed/1e6)
    print(nm,'old min/median',[round(float(f(T[b.OLD])),1) for f in (np.min,np.median)],'new',[round(float(f(T[None])),1) for f in (np.min,np.median)],flush=True)
