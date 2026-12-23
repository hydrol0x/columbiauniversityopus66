import sys; sd=int(sys.argv[1]); tm=float(sys.argv[2]); st=sys.argv[3]; sg=float(sys.argv[4])
exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/fr.py').read())
if st.startswith('s_'): x0,a,b=seedfrom(st); print('seed',a,b,x0.round(2).tolist()); np.save(D+f'fi_{sd}.npy',x0)
else: x0=np.load(D+st)
print('start',cost2(x0),cost2(x0,True),flush=True)
if tm>0:
    s0=np.r_[[.4]*3,[.4]*3,.12,[.12]*(2*M),[.05]*3]*sg; r=cma(cost2,x0,s0,5000,pop=20,seed=sd,tm=tm); np.save(D+f'f_{sd}.npy',r[1]); print(sd,r[0],cost2(r[1],True)); print(r[1].round(3).tolist())
