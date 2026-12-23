import json,sys; S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
f,step,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); P=json.load(open(S+f+'.poses.json')); F=json.load(open(S+f+'.fit.json')); o=[]; T=sorted(map(int,P))
for a in range(0,T[-1]+1,step):
    c=[(F[s][0]*F[s][0]/F[s][1]/(1+F[s][2]/10),s) for s in (str(k) for k in range(a,a+step,2)) if s in P and s in F]
    if c: o.append(max(c)[1])
for k in range(n): print(','.join(o[k::n]))
