import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
X=load(sys.argv[1],'tour_*'); BN=names(); p=dict(F.CAM); f=shade_factor(X,p); true=(X['h']+X['g'])*f
o=unphone(invert(X['r'],p),X); c=unphone(invert(X['u'],p),X)
D={}
for m in np.unique(X['m']):
    for b in np.unique(X['b'][X['m']==m]):
        k=(X['m']==m)&(X['b']==b)&(X['r'].min(1)>2)&(X['r'].max(1)<240)
        if k.sum()<400: continue
        q=np.log(np.maximum(o[k],1e-4)/np.maximum(true[k],1e-4)); r=np.log(np.maximum(c[k],1e-4)/np.maximum(true[k],1e-4)); D[(k.sum(),N[m],BN.get(b,'-')[:20])]=(np.exp(np.median(q,0)),np.exp(np.median(r,0)),np.median(X['a'][k],0))
for k,v in sorted(D.items(),key=lambda t:-t[0][0])[:int(sys.argv[2])]: print('%7d %-13s %-21s own picture inverted / true %s   film / ours %s  alb %s'%(*k,v[0].round(2),v[1].round(2),v[2].round(3)))
