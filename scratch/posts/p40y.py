exec(open('p40x.py').read().split("W={")[0])
def solve3(pts,us,c0,sig):
    X=np.array([q[1] for q in pts]+[q[1] for q in us],float); U=np.array([q[0] for q in pts]+[(q[0],0) for q in us],float); n=len(pts)
    def f(c):
        z=p.gz(c[0],c[1])+1.75; cam=[c[0],c[1],z,c[2],c[3],55.5,c[4]]; B=v.basis(cam[3],cam[4],cam[6]); q=(X-np.array(cam[:3]))@B.T; w=np.maximum(q[:,2],.1); xy=q[:,:2]/w[:,None]; r2=(xy**2).sum(1,keepdims=True); xy=xy*(1+v.K1*r2+v.K2*r2*r2); uv=xy*v.focal(55.5)+[320,180]; d=(uv-U)/1.5; d[n:,1]=0
        return np.concatenate([d.ravel(),[(c[0]-c0[0])/sig,(c[1]-c0[1])/sig,c[4]/3]])
    r=so.least_squares(f,c0,x_scale=[1,1,2,2,2],loss='soft_l1'); c=r.x; print(np.round(c,2),'res',np.round(r.fun*1.5,1)); return [c[0],c[1],p.gz(c[0],c[1])+1.75,c[2],c[3],55.5,c[4]]
import scipy.optimize as so
M=lambda x,z:(-100.2,17.81+x,z)
US={'406':[(613,M(37.92,54.5)),(569,M(30.41,50)),(482.6,M(15.13,50)),(527.4,M(22.77,48.8))],'404':[(587.3,M(37.92,54.5)),(546,M(30.41,50)),(465,M(15.13,50)),(507,M(22.77,48.8))]}
for s,x in (('404',-20.5),('406',-23)): g,P=F[s]; p.P[s]=solve3([(g(*a),b) for a,b in P],US[s],[x,39.5,205,8,0],4.)
def R(s,L): return [(int(s),)+tuple(F[s][0](x,y)) for x,y in L]
def pt(n,L): X,r,H,D=mt.multi(L); print(n,np.round(X,1),'deg',np.round(r,1),'h',np.round(H,2),'D',np.round(D,0))
a,b=F['404'][0],F['406'][0]
pt('near',[(404,)+a(426,1313),(406,)+b(368,1812)]); pt('second',[(404,)+a(128,1340),(406,)+b(98,1850)]); pt('third',[(404,)+a(45,1345),(406,)+b(28,1855)])
k=6.923; pt('412L',[(404,380+483/k,170+(1138-904)/k),(406,440+190/k,170+178/k)]); pt('412R',[(404,380+887/k,170+(1112-904)/k),(406,440+670/k,170+145/k)])
for x,y in [(-38.7,21.6),(-37.5,21.6),(-36,21.6),(-34,21.6),(-38.7,5),(-36,5),(-38.7,-8),(-36,-8)]:
    o=[]
    for s in ('404','406'):
        cam=p.P[s]; q=v.basis(cam[3],cam[4],cam[6])@(np.array([x,y,p.gz(x,y)+3.98])-np.array(cam[:3])); xy=q[:2]/q[2]; r2=(xy**2).sum(); xy=xy*(1+v.K1*r2+v.K2*r2*r2); o.append(np.round(xy*v.focal(55.5)+[320,180],0))
    print((x,y),o)
print('film near',a(426,1313),b(368,1812),'2',a(128,1340),b(98,1850),'3',a(45,1345),b(28,1855))
for y,X in ((42.9,-45.6),(38.6,-45.6)):
    for s in ('404','406'):
        cam=p.P[s]; q=v.basis(cam[3],cam[4],cam[6])@(np.array([X,y,p.gz(X,y)+4.88])-np.array(cam[:3])); xy=q[:2]/q[2]; r2=(xy**2).sum(); xy=xy*(1+v.K1*r2+v.K2*r2*r2); print(X,y,s,np.round(xy*v.focal(55.5)+[320,180],0))
