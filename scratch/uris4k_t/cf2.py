import sys; sd=int(sys.argv[1]); src=sys.argv[2]; tm=float(sys.argv[3]); sg=float(sys.argv[4])
exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/cf.py').read())
cv2.setNumThreads(1); x0=np.load(D+src); t=time.time(); [cost(x0) for _ in range(20)]; print('ms',(time.time()-t)*50,'start',cost(x0))
r=cma(cost,x0,np.array([.3,.3,.2,.2,.2,.25,.04]+[.3,.35,.2,.4]*((len(x0)-8)//4)+[.4])*sg,3000,pop=20,seed=sd,tm=tm); print(sd,r[0],np.round(cost(r[1],True),3)); print(r[1].round(3)); np.save(D+f'x_{sd}.npy',r[1])
