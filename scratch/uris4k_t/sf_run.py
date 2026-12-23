import sys; sd=int(sys.argv[1]); tm=float(sys.argv[2]); st=sys.argv[3] if len(sys.argv)>3 else ''; sg=float(sys.argv[4]) if len(sys.argv)>4 else 1.
exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/sf.py').read())
rg=np.random.default_rng(sd)
if st: x0=np.load(D+st)
else:
    B=[]
    for k in range(900):
        x=start(rg.uniform(.2,.9),rg.uniform(-.4,.4),rg.uniform(1.,1.4),rg.uniform(.9,1.5),rg.uniform(.9,1.5),rg.uniform(3.2,5.4)); q=rg.integers(4); x[14]=np.pi/4+q*np.pi/2+rg.uniform(-.3,.3); x[10]+=rg.uniform(-.9,.9); x[8]+=rg.uniform(-.7,.7); x[18]+=rg.uniform(-3.2,3.2); x[16]=rg.uniform(1,3); x[7]=rg.uniform(.1,1.4); x[-1]=rg.uniform(.6,2); B.append((cost2(x),tuple(x)))
    B.sort(key=lambda t:t[0]); x0=np.array(B[0][1]); print('start',B[0][0],B[1][0],flush=True)
t=time.time(); cost2(x0); print('ms',(time.time()-t)*1000,flush=True)
s0=np.array([.05,.05,.05,.05,.05,.05,.005]+[.3,.4,.15,.3]*NA+[.4])*sg
r=cma(cost2,x0,s0,5000,pop=18,seed=sd,tm=tm); np.save(D+f's_{sd}.npy',r[1]); print(sd,r[0],cost2(r[1],True)); print(r[1].round(3).tolist())
