import sys; sd=int(sys.argv[1]); tm=float(sys.argv[2]); st=sys.argv[3]; sg=float(sys.argv[4])
exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/sp.py').read())
if st=='-':
    az_,el_=np.radians([200,23]); np_=np.array([np.cos(el_)*np.cos(az_),np.cos(el_)*np.sin(az_),np.sin(el_)]); r_=nz(np.cross([0,0,1.],np_)); up=np.cross(np_,r_); C=np.array([-.15,53.7,48.4]); ring=lambda a,o:C+1.17*(np.cos(np.radians(a))*r_+np.sin(np.radians(a))*up)+np_*o
    P=np.array([[2.4,52.9,47.5],[1.3,52.95,47.2],ring(0,-.5),ring(55,-.2),ring(105,0),ring(155,0),ring(205,.1),ring(250,.2),[-1.0,52.2,47.5]]); x0=np.r_[0,0,0,P.ravel(),0,0,0,0,np.zeros(NC+1)]
    k=6+3*NC; t_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(unpack(x0)[0],axis=0),axis=1)**.8)]; c,U,W,d,tt,cs,h=frames(x0); T=np.linspace(0,t_[-1],len(c))
    for j in range(1,NC+2):
        i=int(np.argmin(abs(T-t_[j])))
        if j==NC+1: x0[k+j]=-roll_err((U[-1],W[-1]),Wc)
        elif j>=3: ph=np.arctan2(np_@W[i],np_@U[i]); x0[k+j]=ph-np.pi/4      # a corner of the section looks along the axis
    rg=np.random.default_rng(sd); y=x0[k+1:]; g=y[5]; q=np.pi/2*np.round((g)/(np.pi/2)) if sd%2 else np.pi/2*np.floor(g/(np.pi/2)); y-=q; y[2:]=np.unwrap(y[2:],period=np.pi/2); y[0]=y[2]*.33; y[1]=y[2]*.67; best=None
    for e in range(-2,3):
        for sgn in (1,-1):
            z=x0.copy(); z[k+1:]=y*sgn; z[-1]=y[-1]*sgn+e*np.pi/2; v=cost2(z)
            if best is None or v<best[0]: best=(v,z,sgn,e)
    print('best start',best[0],best[2:],np.round(best[1][k:],2)); x0=best[1]; np.save(D+f'i_{sd}.npy',x0)
else: x0=np.load(D+st)
s0=np.r_[[.3]*3,[.25]*(3*NC),[.3]*3,.3,[.3]*(NC+1)]*sg; print('start',cost2(x0),flush=True)
r=cma(cost2,x0,s0,5000,pop=22,seed=sd,tm=tm); np.save(D+f's_{sd}.npy',r[1]); print(sd,r[0],cost2(r[1],True)); print(r[1].round(3).tolist())
