from late import *
D=[load(s,'after') for s in F]
for d in D:
    d['fq']=qs(d['film']); k=max(1,len(d['c'])//1500); c=d['c'][::k]; u=d['uv'][::k]; m=np.exp(np.log(c).mean(0))
    def g(p): return np.exp(p[:3])*(c/m)**np.array([p[3],p[4],p[5]])
    f=lambda p:np.r_[(qs(post(g(p),2.**d['ev'],'overcast',u))-d['fq']).ravel()/6,(p[3:]-1)*1.2,(p[4]-p[3])*1.5,(p[5]-p[4])*1.5]
    s=least_squares(f,np.r_[np.log(late(m[None],d['t'],P0)[0]),1,1,1],loss='soft_l1'); a=qs(post(g(s.x),2.**d['ev'],'overcast',u))
    print(d['s'],'t%.2f'%d['t'],'day',m.round(2),'->',np.exp(s.x[:3]).round(3),'ratio',(np.exp(s.x[:3])/m).round(3),'pow',s.x[3:].round(2),'film',d['fq'][[0,4,7]].round().astype(int).tolist(),'fit',a[[0,4,7]].round().astype(int).tolist())
