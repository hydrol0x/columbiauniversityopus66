from px import *; np.set_printoptions(precision=2,suppress=True)
KIND.update(BB=(3.5,.7,.46),SP=(3.6,.6,.45),LB=(4.5,.6,.55),SL=(2.9,.8,.45),ML=(2.6,.62,.86),MB=(1.85,.62,.86))
def show(b,k):
    for df in(True,):
        r=fit(b,k,dimfree=df)
        if r: print(b,k,'free' if df else '',r['x'].round(2),r['y'].round(2),round(float(r['yaw']),1),'n',r['n'],'rms',round(r['rms'],2),'dim',np.array(r['dim']).round(2),sorted({a[0] for a in r['A']}))
import sys
for q in sys.argv[1:]:
    p=q.split(','); show(tuple(map(float,p[:3])),p[3])
