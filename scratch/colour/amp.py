import sys,re; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
al=dict(LIMESTONE=(.255,.224,.186),JURA=(.22,.18,.155),PALESTONE=(.27,.24,.21),TERRACOTTA=(.2,.17,.13),BRICK_HALL=(.115,.062,.053),BRICK_CHAPEL=(.105,.054,.048),HERRINGBONE=(.096,.043,.038),HEX=(.079,.068,.059),STEP=(.23,.2,.17),LAWN=(.16,.15,.056))
rg=np.array([.77,-.23,0]); yb=np.array([.07,.07,-.93]); K=.75
for l in open(S+'colour/rep_t2.txt').read().split('scale:')[1].splitlines()[1:]:
    n=l.split()[0]; v=[[list(map(float,s.split('/'))) for s in q.split('|')] for q in re.findall(r'm: ([\d./]+\|[\d./]+)',l)]; f=np.array(v)      # scale, film/ours, Lab
    miss=lambda a:np.sqrt(np.maximum(f[a,0]**2-f[a,1]**2,0))*K; br=miss(4); mid=np.sqrt(np.maximum(miss(1)**2-br**2,0)); a=np.array(al[n]); q0=oklab(a); J=np.stack([(oklab(a*(1+.01*d))-q0)*1e5 for d in (np.ones(3),rg,yb)],1)   # Lab x1000 per unit share
    inv=lambda s:np.sqrt(np.linalg.solve(np.abs(J)**2*np.eye(3)+0*J,s**2)) # diagonal: light->L, rg->a, yb->b
    print('%-13s broad %s   middling %s'%(n,inv(br).round(3),inv(mid).round(3)))
