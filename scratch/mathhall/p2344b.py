import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('p2344.py').read())
uv=np.array([p[1] for p in pts],float); P0=np.array([face(*p[0]) for p in pts],float)
def run(fz=None,ffov=False,fk=False,cy=False):
    def unpack(v):
        c=list(v[:6]); 
        if fz is not None: c[2]=fz
        fov=v[6] if ffov else FOV; k=v[7] if fk else 1; dy=v[8]*100 if cy else 0; return c,fov,k,dy
    def f(v):
        c,fov,k,dy=unpack(v); P=P0.copy(); P[:,2]*=k; return (proj(P,c,fov)+[0,dy]-uv).ravel()
    best=None
    for g in ([-166,42,-4,-18,6,0,FOV,1,0],[-160,37,-3,-33,11,-1,FOV,1,0],[-160,37,-5,-33,5,-1,FOV,1,0]):
        r=least_squares(f,g,loss='soft_l1',f_scale=1.5,x_scale=[1,1,1,1,1,1,1,.05,.1]); 
        if best is None or r.cost<best.cost: best=r
    c,fov,k,dy=unpack(best.x); e=np.hypot(*f(best.x).reshape(-1,2).T); print('z',fz,'fov',ffov,'k',fk,'cy',cy,'->',np.round(c,2),'fov %.1f k %.3f dy %.1f rms %.2f'%(fov,k,dy,np.sqrt((e**2).mean())))
run(); run(-5.1); run(-5.1,ffov=True); run(-5.1,fk=True); run(None,ffov=True); run(None,fk=True); run(None,cy=True); run(-5.1,cy=True); run(-5.1,cy=True,ffov=True); run(-5.1,fk=True,ffov=True)
