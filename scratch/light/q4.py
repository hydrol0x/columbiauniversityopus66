exec(open('/tmp/claude-0/s/948675706019/scratchpad/light/fit4.py').read())
z=np.load(S+'f4.npz'); g,E,C=z['g'],z['E'],z['C']
r=fwd(g,E[fi],C[ci])-D['y']
# neutral response of the engine now
t=np.arange(-9,7); v=.18*2.**t; n=np.repeat(v[:,None],3,1)
def eng(c,hi=.85,toe=.85,sat=1.2):
    c=agx(c,sat); l=c.max(-1,keepdims=True); k=1+hi*ss(.56,.88,l)*(1-l)/np.maximum(l,.1); tt=.35*hi*ss(.6,.95,l); c=c*k*(1-tt)+l*k*tt; l=np.maximum(c@Lw,0)[...,None]; return np.clip(c*(1+toe*((.42+.49*ss(.10,.42,l)+.09*ss(.82,.96,l))-1)),0,1)
print('engine neutral EV:code',' '.join('%d:%.0f'%(a,b*255) for a,b in zip(t,eng(n)[:,1])))
# quantile curve: exposure with class and frame taken out
sat,hz=g[NK:NK+2]; f=1-(1-D['f0'])**hz; c=np.maximum(D['nf'],1e-5)*np.exp(C[ci]); c=c*(1-f[:,None])+D['fc']*f[:,None]; c=c*np.exp(E[fi])*np.exp2(-D['lum'])[:,None]*(1-VG*D['r2'])[:,None]; x=np.log2(np.maximum(c@Lw,1e-7)/.18); y=D['y']@Lw
q=np.r_[.002,.005,.01,.02,.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95,.98,.99,.995]; print('quantiles  EV:film code',' '.join('%.1f:%.0f'%(a,b*255) for a,b in zip(np.quantile(x,q),np.quantile(y,q))))
print('fitted curve at those EV ',' '.join('%.1f:%.0f'%(a,b*255) for a,b in zip(np.quantile(x,q),curve(np.quantile(x,q),g[:NK]))))
rl=(D['y']-(r+D['y']))@Lw*255
print('residual film-model, luma, by distance'); 
for a,b in((0,5),(5,10),(10,20),(20,40),(40,80),(80,150),(150,300),(300,600)): k=(D['z']>=a)&(D['z']<b); print(a,b,k.sum(),np.round(np.median(rl[k]),1),np.round(np.median((-r[k]*255),0),1))
print('by occlusion'); o=D['ga']*D['ao']
for a,b in((0,.2),(.2,.35),(.35,.5),(.5,.65),(.65,.8),(.8,.9),(.9,1.01)): k=(o>=a)&(o<b); print(a,b,k.sum(),np.round(np.median(rl[k]),1))
print('by facing z'); 
for a,b in((-1.1,-.7),(-.7,-.2),(-.2,.2),(.2,.7),(.7,1.1)): k=(D['nz']>=a)&(D['nz']<b); print(a,b,k.sum(),np.round(np.median(rl[k]),1))
print('frames: E (EV) g, r/g, b/g'); e=E/np.log(2); 
for i,s in enumerate(fs): print(s,np.round([e[i,1],np.exp(E[i,0]-E[i,1]),np.exp(E[i,2]-E[i,1])],2),end=' | ' if i%5<4 else '\n')
