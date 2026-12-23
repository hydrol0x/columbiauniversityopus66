from late import *
# late(c,t): K(t) by knots, contrast about a pivot by luminance, separate dimming of the blue gaps
T_=np.array([0,.3,.55,.9])
def model(c,t,p):
    k=np.vstack([[0,0,0],p[:9].reshape(3,3)]); K=np.array([np.interp(t,T_,k[:,i]) for i in range(3)]); a=min(1,t/.35); g=p[9]*a; w=ss(.15,.85,c[...,0]/np.maximum(c[...,2],1e-3))[...,None]; l=np.maximum((c@LU)[...,None]/2.5,1e-3)
    return c*np.exp(K)*l**g*np.exp(p[10:13]*a*(1-w))
P1=np.r_[np.log([.3,.5,.75]),np.log([.08,.55,1.]),np.log([.05,.45,.72]),.6,0,0,0]
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else 'after'; import json; EV=json.load(open('ev.json')); D=[load(s,out) for s in F]
    for d in D: d['ev']=EV[str(d['s'])]; d['fq']=qs(d['film']); k=max(1,len(d['c'])//1500); d['cs']=d['c'][::k]; d['us']=d['uv'][::k]
    def f(p):
        r=[(qs(post(model(d['cs'],d['t'],p),2.**d['ev'],'overcast',d['us']))-d['fq']).ravel()/8 for d in D]; k=p[:9].reshape(3,3)
        return np.concatenate(r+[(p-P1)*1.2,(k[1]-k[0])*1.5,(k[2]-k[1])*2.5,[(p[9]-.6)*12],(p[10:13]-np.log([1.6,1.4,1.2]))*20])
    s=least_squares(f,P1,loss='soft_l1'); print(np.exp(s.x[:9]).reshape(3,3).round(3).tolist(),'g',s.x[9].round(2),'blue',np.exp(s.x[10:]).round(3),'cost',s.cost,(f(P1)**2).sum()/2)
    for d in D: a=qs(post(model(d['cs'],d['t'],s.x),2.**d['ev'],'overcast',d['us'])); print(d['s'],'film',d['fq'][[0,4,7]].round().astype(int).tolist(),'new',a[[0,4,7]].round().astype(int).tolist(),'mean',(a.mean(0)-d['fq'].mean(0)).round().astype(int).tolist())
