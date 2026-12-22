exec(open('/tmp/claude-0/s/948675706019/scratchpad/plaza/ped.py').read().split("c=s.x[27:33]")[0])
C={q:s.x[15+6*i:21+6*i] for i,q in enumerate(V)}
def R(q,U,V_): c=C[q]; B=v.basis(c[3],c[4],c[5]); fo=v.focal(fov[q]); d=np.array([(U-1920)/fo,(V_-1080)/fo,1])@B; return c[:3],d/np.linalg.norm(d)
def meet(*a):
    A=np.zeros((3,3)); b=np.zeros(3); L=[R(*t) for t in a]
    for o,d in L: P=np.eye(3)-np.outer(d,d); A+=P; b+=P@o
    p=np.linalg.solve(A,b); return p.round(3),[round(float(np.linalg.norm((np.eye(3)-np.outer(d,d))@(p-o))),3) for o,d in L]
def pl(ax,val,q,U,V_): o,d=R(q,U,V_); return (o+d*((val-o[ax])/d[ax])).round(3)
