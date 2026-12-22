# saturation without regression dilution: class medians of chroma, film against model, one point per class and hour group
exec(open('/tmp/claude-0/s/948675706019/scratchpad/light/fit4.py').read())
z=np.load(S+'f5.npz'); E,C=z['E'],z['C']
a_,b_=.835,1.45
def pipe(c,sat): v=np.maximum(c@M,1e-7)/.18; y=v**a_; v=y*(1+1e-4*y**3)/(y+b_); l=(v@Lw)[:,None]; return np.clip((l+(v-l)*sat)@I,0,1.05)
f=D['f0'][:,None]; c0=np.maximum(D['nf'],1e-5)*(1-f)+D['fc']*f
# where do the residuals sit in the picture?
c=c0*np.exp(C[ci]); base=np.exp(E[fi])*np.exp2(-D['lum'])[:,None]*(1-.22*D['r2'])[:,None]; r=D['y']-pipe(c*base,.85); rl=r@Lw*255; r2=D['r2']; 
print('film - model by radius'); 
for a,b in zip(np.arange(0,.7,.1),np.arange(.1,.8,.1)): k=(r2>=a)&(r2<b); print('%.1f %.1f %.1f  ground %.1f wall %.1f'%(b,np.median(rl[k]),k.sum(),np.median(rl[k&(D['nz']>.7)]),np.median(rl[k&(abs(D['nz'])<.3)])))
yy=D['yy']/90.
for a in np.arange(0,1,.125): k=(yy>=a)&(yy<a+.125); print('row %.2f: %.1f n %d'%(a,np.median(rl[k]),k.sum()),end=' | ')
print()
for sat in (.85,1.,1.2):
    P=[]
    for grp in ((0,1020),(1020,2020)):
        kf=(D['s']>=grp[0])&(D['s']<grp[1])
        # frame balance only (no class terms): median log ratio per frame
        m=pipe(c0*base,sat); L=np.log(np.maximum(D['y'],.01)/np.maximum(m,.01)); ef=np.zeros((len(fs),3))
        for i in np.unique(fi[kf]): k=fi==i; ef[i]=np.median(L[k],0)
        mm=m*np.exp(ef[fi]); 
        for i,cl in enumerate(cs):
            k=kf&(ci==i)
            if k.sum()<150: continue
            y=np.median(D['y'][k],0); q=np.median(mm[k],0); P.append((names[cl],k.sum(),y,q))
    cy=np.array([p[2]-p[2]@Lw for p in P]); cq=np.array([p[3]-p[3]@Lw for p in P]); ly=np.array([p[2]@Lw for p in P]); lq=np.array([p[3]@Lw for p in P]); w=np.sqrt([p[1] for p in P]); 
    cy=cy/ly[:,None]; cq=cq/lq[:,None]; mu=lambda a:(a*w[:,None]).sum(0)/w.sum(); cy-=mu(cy); cq-=mu(cq); num=(w[:,None]*cy*cq).sum(); print('sat',sat,'chroma film on model: slope %.2f, spread ratio %.2f, corr %.2f'%(num/(w[:,None]*cq*cq).sum(),np.sqrt((w[:,None]*cy**2).sum()/(w[:,None]*cq**2).sum()),num/np.sqrt((w[:,None]*cq*cq).sum()*(w[:,None]*cy*cy).sum())))
for p,a,b in zip(P,cy,cq): print(f'{p[0]:12} {p[1]:5d} film {np.round(p[2]*255)} model {np.round(p[3]*255)}  chroma film {np.round(a,2)} model {np.round(b,2)}')
