src=open('n716.py').read().split('c0=json')[0]; exec(src); import vw
def f(q,z):
    c=[*q[:5],55.5,q[5]]; r=[]
    for (u,w),ax,pl,co,val in cons:
        o,d=vw.ray(c,u,w); i='xyz'.index(ax); t=(pl-o[i])/d[i]; j='xyz'.index(co); r.append(np.clip((o[j]+d[j]*t-val)*12,-200,200) if t>0 else 200)
    if z: r.append((q[2]-z)*20)
    return np.array(r)
for z in (None,47.95):
    best=None
    for i in [[47.5,118.7,48,-17,22,0],[45,122,48,-17,22,0],[50,115,48,-20,22,0]]:
        r=least_squares(f,i,args=(z,),x_scale=[1,1,.3,3,3,3],loss='soft_l1',f_scale=2)
        if best is None or r.cost<best.cost: best=r
    print(z,best.x.round(2).tolist(),round(best.cost,1),f(best.x,z).round(0).tolist())
