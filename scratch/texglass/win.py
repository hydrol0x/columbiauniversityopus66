# windows of film and render: quantiles of brightness and mean colour of the panes, walls of the same frame give the exposure
import sys,os,glob,numpy as np,cv2; sys.path.insert(0,'tools'); import light_fit as F
N=F.materials(); G=[N.index(k) for k in ('GLASS','CURTAINWALL','LITROOM')]; ref=[N.index(k) for k in N if k.startswith('BRICK') or k in('LIMESTONE','CITYWALL','GRANITE')]
lin=lambda c:(c.astype(np.float32)/255)**2.2
al={}
for d in sys.argv[1:]:
    R=[]
    for p in sorted(glob.glob(d+'/*.npz')):
        q=dict(np.load(p)); s=int(os.path.basename(p)[:4])
        if s not in al: al[s]=F.align(q['film'],q['rgb'])
        film,seen=al[s]; i=q['id']; e=cv2.morphologyEx(i.astype(np.float32),cv2.MORPH_GRADIENT,np.ones((3,3)))>0; ok=~e&(seen>.4)&(q['z']>0)&(film.max(-1)>4); g=np.isin(i,G)&ok&(q['z']<120); w=np.isin(i,ref)&ok
        if g.sum()<250 or w.sum()<800: continue
        a,b=lin(film)[...,::-1],lin(q['rgb'])[...,::-1]; k=np.median(a[w],0)/np.median(b[w],0); a=a/k; L=np.array([.2126,.7152,.0722])
        R.append((s,g.sum(),*np.quantile(a[g]@L,(.1,.25,.5,.75,.9)),*np.quantile(b[g]@L,(.1,.25,.5,.75,.9)),*a[g].mean(0),*b[g].mean(0)))
    R=np.array(R); np.save(d+'_win.npy',R); print(d.split('/')[-1],len(R),'frames')
    for nm,k in (('day',R[:,0]<1020),('evening',R[:,0]>=1020)):
        T=R[k]; wt=np.minimum(T[:,1],4000)**.5
        def wm(x): o=np.argsort(x); c=np.cumsum(wt[o]); return x[o][np.searchsorted(c,c[-1]/2)]
        print(' ',nm,k.sum(),'film/ours at 10 25 50 75 90 %%: %s   mean r g b %s   abs log err %.3f'%(' '.join('%.2f'%np.exp(wm(np.log((T[:,2+j]+2e-3)/(T[:,7+j]+2e-3)))) for j in range(5)),' '.join('%.2f'%np.exp(wm(np.log(T[:,12+j]/T[:,15+j]))) for j in range(3)),np.average(np.abs(np.log((T[:,2:7]+2e-3)/(T[:,7:12]+2e-3))).mean(1),weights=wt)))
