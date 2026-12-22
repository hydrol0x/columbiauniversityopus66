import numpy as np
g=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/gnd.npy')
q=g[(np.hypot(g[:,0]+.4,g[:,1]+120.7)<2.9)&(g[:,1]>-122.6)]
top=q[q[:,2]>42.33]; ring=q[(q[:,2]>41.96)&(q[:,2]<42.1)]; low=q[(q[:,2]<41.77)]; mix=q[(q[:,2]>=42.1)&(q[:,2]<=42.33)]; mix2=q[(q[:,2]>=41.77)&(q[:,2]<=41.96)]
print(len(top),len(ring),len(low),len(mix),len(mix2))
best=[]
for cx in np.arange(-.8,.2,.05):
  for cy in np.arange(-121.2,-120.2,.05):
    d=lambda a: np.hypot(a[:,0]-cx,a[:,1]-cy)
    dt,dr,dl,dm,dm2=map(d,(top,ring,low,mix,mix2))
    for R1 in np.arange(.9,1.6,.04):
      for R2 in np.arange(1.4,2.5,.05):
        e=np.maximum(0,dt-R1).sum()+np.maximum(0,R1-dr).sum()+np.maximum(0,dr-R2).sum()+np.maximum(0,R2-dl).sum()+.5*np.maximum(0,abs(dm-R1)-.12).sum()+.5*np.maximum(0,abs(dm2-R2)-.12).sum()
        best.append((e,cx,cy,R1,R2))
best.sort(); 
for b in best[:15]: print(np.round(b,3))
b=np.array(best[:300]); print(b.mean(0).round(3),b.std(0).round(3))
c=best[0]
for n,a in (('top',top),('mix',mix),('ring',ring),('mix2',mix2),('low',low)): dd=np.hypot(a[:,0]-c[1],a[:,1]-c[2]); print(n,np.sort(dd).round(2)[:12],np.sort(dd).round(2)[-12:])
