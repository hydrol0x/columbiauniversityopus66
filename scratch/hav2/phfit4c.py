exec(open('phfit4.py').read().split("print(len(p))")[0])
e=lambda u,w:((u/5)*1.92,(30+w/5)*1.92)
g=lambda u,w:((395+u/6)*1.92,(170+w/6)*1.92)
q=[((-118.42,134.57,67.18),g(664,1412)),((-97.33,134.57,67.18),g(152,908)),((-104.05,126.75,80.92),e(1545,350)),((-104.05,129.35,80.92),e(1778,352)),((-112.45,129.35,80.92),e(1887,505))][:4]
P=np.array([a[0] for a in p+q],float); U=np.array([a[1] for a in p+q],float); Wt=np.array([1.]*len(p)+[.8]*len(q))
NC=np.array([(-97.20,138.75,70.),(-97.20,138.75,85.)]); NU=523*1.92
def pr(P,c,kk):
    q=(P-np.array(c[:3]))@v.basis(c[3],c[4],c[6]).T; z=q[:,2]; xy=q[:,:2]/np.maximum(z,1e-3)[:,None]; r2=(xy**2).sum(-1,keepdims=True); return xy*(1+kk*r2)*v.focal(c[5])+[1920,1080],z
cc=lambda a:[a[0],a[1],a[2],a[3]*10,a[4]*10,a[6]*10,a[5]*10]
def res(a):
    uv,d_=pr(P,cc(a),a[7]); n,_=pr(NC,cc(a),a[7]); return np.concatenate([((uv-U)/6*Wt[:,None]).ravel(),(n[:,0]-NU)/6])
best=None
for s0 in ([-66.7,161.5,54.8,17.75,.08,0,8.5,.007],[-40,170,52,18,.3,0,6.,0],[-20,180,52,18.5,.3,0,4.5,0]):
    s=least_squares(res,s0,loss='soft_l1'); c=cc(s.x); print([round(float(x),3) for x in c],round(float(s.x[7]),4),'cost',round(s.cost,2))
    if best is None or s.cost<best[0]: best=(s.cost,c,float(s.x[7]))
uv,_=pr(P,best[1],best[2]); print((uv-U).round(0).tolist()); print(pr(NC,best[1],best[2])[0][:,0]-NU)
pickle.dump(([float(x) for x in best[1]],best[2]),open('ph4.pkl','wb'))
import json
f='mycams.json'; m=json.load(open(f)); m['ph:4']={'cam':[float(x) for x in best[1]],'k':best[2]}; json.dump(m,open(f,'w'))
