exec(open('/tmp/claude-0/s/948675706019/scratchpad/light/fit4.py').read())
z=np.load(S+'f4.npz'); g=z['g'].copy(); g[NK+4:]=0; g[NK+1]=1; g[NK+2]=1; g[NK+3]=0
R=solve(fs,list(range(NK))+[NK],g,E0=z['E'],C0=z['C']); g,E,C,r=R[:4]; print('fixed veil 0, haze 1, lamps 1, ao 1: cost',R[4],'med',255*err(r,slice(None))[0],'sat',g[NK])
f=1-(1-D['f0']); 
def expo(E,C): c=np.maximum(D['nf'],1e-5)*np.exp(C[ci]); c=c*(1-f[:,None])+D['fc']*f[:,None]; return c*np.exp(E[fi])*np.exp2(-D['lum'])[:,None]*(1-VG*D['r2'])[:,None]
for it in range(4):      # quantile curve, then frames and classes again under it
    c=expo(E,C); x=np.log2(np.maximum(c@Lw,1e-7)/.18); y=D['y']@Lw; qs=np.linspace(.001,.999,400); xq,yq=np.quantile(x,qs),np.quantile(y,qs); kn=X0+np.arange(NK); v=np.interp(kn,xq,yq); lo=kn<xq[8]; hi=kn>xq[-8]; v[lo]=np.minimum(v[~lo][0],v[~lo][0]*2.**((kn[lo]-kn[~lo][0])*.8)); h0=np.nonzero(~hi)[0][-1]; v[hi]=np.minimum(v[h0]+(kn[hi]-kn[h0])*.09,.98+.001*np.arange(hi.sum())); v=np.maximum.accumulate(v+1e-6*np.arange(NK)); g[:NK]=np.r_[v[0],np.log(np.maximum(np.diff(v),1e-5))]
    R=solve(fs,[NK],g,E0=E,C0=C,it=12); g,E,C,r=R[:4]; print(it,'cost %.0f med %.2f sat %.2f'%(R[4],255*err(r,slice(None))[0],g[NK]),' '.join('%d:%.0f'%(a,b*255) for a,b in zip(kn,v)))
np.savez(S+'f5.npz',g=g,E=E,C=C,fs=fs,cs=cs)
c=expo(E,C); x=np.log2(np.maximum(c@Lw,1e-7)/.18); q=np.r_[.002,.005,.01,.02,.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95,.98,.99,.995]
for a,b in((0,500),(500,1020),(1020,1420),(1420,2020)): k=(D['s']>=a)&(D['s']<b); print(a,b,' '.join('%.1f:%.0f'%(u,w*255) for u,w in zip(np.quantile(x[k],q),np.quantile(y[k],q))))
for a,b in((0,8),(8,25),(25,70),(70,600)): k=(D['z']>=a)&(D['z']<b); print('z',a,b,' '.join('%.1f:%.0f'%(u,w*255) for u,w in zip(np.quantile(x[k],q),np.quantile(y[k],q))))
