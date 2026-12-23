import sys; sys.argv=['x']
exec(open('allid.py').read().split("a=np.load")[0])
from scipy.optimize import minimize
Z=1.61; h=S[(abs(S[:,0])<.2)&(S[:,2]>2)]; print('head/wreath top over plinth',h[:,2].max()-Z,'at y',h[h[:,2]>h[:,2].max()-.15][:,1].mean().round(2))
a=np.load('../posts/pts.npy')[:,:3]; m=(abs(a[:,0]+.2)<1.35)&(a[:,1]>-53.6)&(a[:,1]<-51.4)&(a[:,2]>46.72); L=a[m]; print(len(L)); print(np.round(L[np.argsort(L[:,2])],2).tolist())
F=S[S[:,2]>Z+.02]-[0,0,Z]
def tr(p): return np.stack([F[:,0]*p[3]+p[0],F[:,1]*p[4]+p[1]+p[5]*F[:,2],F[:,2]*p[2]+46.6],1)
def cost(p): d=cKDTree(tr(p)).query(L)[0]; return (np.minimum(d,.3)**2).mean()+.02*((p[3]-1)**2+(p[4]-1.1)**2*.5+(p[2]-p[3])**2*.5+p[5]**2*.05)
best=min((minimize(cost,[-.2,y,1.12,1.05,1.1,s],method='Nelder-Mead',options=dict(maxiter=90,xatol=.004,fatol=1e-6)) for y in (-52.6,-52.2) for s in (0,.2)),key=lambda r:r.fun); p=best.x; d=cKDTree(tr(p)).query(L)[0]; print('tx ty zscale xscale yscale shear',p.round(3),'rms',np.sqrt((d**2).mean()).round(3),'median',np.median(d).round(3)); T=tr(p); print('front of figure',T[:,1].min().round(2),'top',T[:,2].max().round(2))
