from late import *
D=[load(s,'after') for s in [10,96,128,150,160,168,216,228,436,800,980]]
for d in D: d['fq']=qs(d['film']); k=max(1,len(d['c'])//1500); d['cs']=d['c'][::k]; d['us']=d['uv'][::k]
def model(c,p):
    w=ss(.15,.85,c[...,0]/np.maximum(c[...,2],1e-3))[...,None]; l=np.maximum((c@LU)[...,None]/2.5,1e-3); return c*np.exp(p[:3])*l**p[3]*np.exp(p[4:7]*(1-w))
f=lambda p:np.concatenate([(qs(post(model(d['cs'],p),2.**d['ev'],'overcast',d['us']))-d['fq']).ravel()/8 for d in D]+[p*2])
s=least_squares(f,np.zeros(7),loss='soft_l1'); print('K',np.exp(s.x[:3]).round(2),'g',s.x[3].round(2),'blue',np.exp(s.x[4:]).round(2),s.cost,(f(np.zeros(7))**2).sum()/2)
for d in D: a=qs(post(model(d['cs'],s.x),2.**d['ev'],'overcast',d['us'])); print(d['s'],'film',d['fq'][[0,4,7]].round().astype(int).tolist(),'new',a[[0,4,7]].round().astype(int).tolist())
