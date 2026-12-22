import numpy as np
p=np.load('pupin/pts.npy')
# dome fit
m=(np.hypot(p[:,0]+62.7,p[:,1]-187.6)<3.6)&(p[:,2]>87.5); q=p[m,:3]
from scipy.optimize import least_squares
f=lambda v: np.hypot(np.hypot(q[:,0]-v[0],q[:,1]-v[1]),(q[:,2]-v[2]))-v[3]
r=least_squares(f,[-62.7,187.6,86.5,4.2],loss='soft_l1',f_scale=.1); print('dome sphere',r.x.round(2),np.abs(f(r.x)).mean().round(3))
R=np.hypot(p[:,0]-r.x[0],p[:,1]-r.x[1])
for a in np.arange(0,6,.25):
    k=(R>=a)&(R<a+.25)&(p[:,2]>82); print('%.2f n%d %s'%(a+.12,k.sum(),np.percentile(p[k,2],[5,50,95]).round(2) if k.sum() else ''),end=' | ')
print()
def box(n,x0,x1,y0,y1,zm):
    m=(p[:,0]>x0)&(p[:,0]<x1)&(p[:,1]>y0)&(p[:,1]<y1)&(p[:,2]>zm); q=p[m]; print(n,len(q),q[:,:3].min(0).round(1) if len(q) else '',q[:,:3].max(0).round(1) if len(q) else '', np.percentile(q[:,2],[10,50,90]).round(2) if len(q) else '')
box('ch NW',-91,-86,194,198,83); box('ch SW',-91,-86,182,186,83); box('ch N2',-81,-76,194,198,82.5); box('ch ridge W',-81,-76,189,193,84.4); box('ch NE',-49,-44,194,198,82.5); box('ch ridge E',-49,-44,189,193,84.4)
box('attic all',-73,-53,181,201,82.6); box('W shed',-73,-66.9,182,190.2,85.0); box('W shed2',-70.5,-66,190.2,196,84.3); box('cool',-59.5,-55.5,188.5,199,84.6); box('SE',-59,-54.5,183,188.5,84.6)
def line(ax,lo,hi,a0,a1,st=.5,mn=70):
    o=1-ax; m=(p[:,o]>lo)&(p[:,o]<hi)&(p[:,2]>mn); print('xy'[ax],lo,hi,' '.join('%.1f:%s'%(t+st/2,'-' if (m&(p[:,ax]>=t)&(p[:,ax]<t+st)).sum()<2 else '%.2f'%np.median(p[m&(p[:,ax]>=t)&(p[:,ax]<t+st),2])) for t in np.arange(a0,a1,st)))
line(0,185,186,-73,-52,.25); line(0,193,194,-73,-52,.25); line(0,197,198,-73,-52,.25); line(1,-65,-62,180,201,.25); line(1,-70,-68.5,181,201,.25);line(1,-58,-56.5,181,201,.25)
line(1,-34.8,-20,184,192,.25); line(0,187,188.5,-35,-22,.5)
# eave outline: min/max of points z 79..80 
e=p[(p[:,2]>79.2)&(p[:,2]<79.8)]
for n,m in (('S pavW',(e[:,0]<-78)&(e[:,1]<182)),('S pavE',(e[:,0]>-48)&(e[:,1]<182))): print(n,np.percentile(e[m,1],[.5,2,5]))
for n,m in (('N W',(e[:,0]<-78)),('N mid W',(e[:,0]>-76)&(e[:,0]<-72)),('N mid E',(e[:,0]>-53)&(e[:,0]<-51)),('N E',(e[:,0]>-47))): k=m&(e[:,1]>196); print(n,np.percentile(e[k,1],[95,98,99.5]))
k=(e[:,1]>184)&(e[:,1]<198)&(e[:,0]<-85); print('W',np.percentile(e[k,0],[.5,2,5])); k=(e[:,1]>184)&(e[:,1]<198)&(e[:,0]>-40); print('E',np.percentile(e[k,0],[95,98,99.5]))
k=(e[:,1]<181.2)&(e[:,0]<-70); print('pavW E edge',np.percentile(e[k,0],[95,98,99.5])); k=(e[:,1]<181.2)&(e[:,0]>-55); print('pavE W edge',np.percentile(e[k,0],[.5,2,5]))
k=(e[:,1]<183)&(e[:,0]>-74)&(e[:,0]<-52); print('main S',np.percentile(e[k,1],[.5,2,5]))
