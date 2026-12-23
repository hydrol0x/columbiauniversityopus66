from cam import *
exec(open('c504.py').read().split('c,rs=runrs')[0].split('from cam import *')[1])
P=np.array([a for a,b in C],float); uv=np.array([(b[0]/4,b[1]/4) for a,b in C]); pr=np.array([-46.6,122.8,48.5]); best=None
for yaw in (140,150,160,125):
    g=np.array([*pr,yaw,18,55.5,0.]); ix=[0,1,2,3,4,6]
    def cam(q): c=g.copy(); c[ix]=q[:6]; return c
    f=lambda q:np.concatenate([(pj(P,cam(q),q[6:8])[0]-uv).ravel(),(q[:3]-pr)*[.4,.3,2],q[6:8]*.05,[q[5]*.2]])
    s=least_squares(f,np.r_[g[ix],0,0],loss='soft_l1',f_scale=2)
    if best is None or s.cost<best[0]: best=(s.cost,cam(s.x),s.x[6:8])
co,c,rs=best; print(co,c.round(2),rs.round(1),((pj(P,c,rs)[0]-uv)).round(1).tolist()); json.dump([list(c),list(rs)],open('c504.json','w'))
