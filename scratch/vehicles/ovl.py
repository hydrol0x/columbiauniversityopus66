import numpy as np,json,re
K={'car_sedan':(2.45,.93),'car_suv':(2.32,.93),'car_hatch':(2.15,.9),'car_taxi':(2.32,.93),'van_delivery':(2.95,1.03),'van_shuttle':(3,1.03),'bus_mta':(6.15,1.29),'car_suvl':(2.65,1.02),'truck_box':(3.75,1.15),'food_truck':(3.45,1.12),'truck_kitchen':(3.75,1.15)}
V=[(l[0],float(l[1]),float(l[2]),float(l[3])-np.pi/2,int(l[4])) for l in (q.split() for q in open('/tmp/claude-0/s/948675706019/scratchpad/vehicles/veh.txt'))]
def fr(v): d=np.array([np.cos(v[3]),np.sin(v[3])]); return d,np.array([-d[1],d[0]])
def pts(v): h,w=K[v[0]]; d,n=fr(v); return np.array([[v[1],v[2]]+a*h*d+b*w*n for a in np.linspace(-1,1,13) for b in np.linspace(-1,1,5)])
def ins(P,v): h,w=K[v[0]]; d,n=fr(v); q=P-[v[1],v[2]]; return ((abs(q@d)<h)&(abs(q@n)<w)).any()
X=np.array([v[1:3] for v in V]); n=0
for i in range(len(V)):
    for j in np.nonzero((abs(X-X[i]).max(1)<13))[0]:
        if j>i and not ((V[i][4]&4 and V[j][4]&8) or (V[i][4]&8 and V[j][4]&4)) and (ins(pts(V[i]),V[j]) or ins(pts(V[j]),V[i])): n+=1; print(V[i],V[j])
print(len(V),'vehicles, overlaps',n); from collections import Counter; print(Counter(v[0] for v in V))
