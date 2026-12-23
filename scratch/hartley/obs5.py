exec(open('obs3.py').read())
G={1360:40.77,1380:40.67,1402:40.47,1504:40.25,1510:40.22,1576:39.82,1710:40.03}
for c,g in G.items(): v=list(CAM[c]); v[2]=g+1.65; CAM[c]=tuple(v)
INIT.update({k:v+.35 for k,v in INIT.items() if v>0})
q=lambda s,l:[(s,x/3.6,60+y/3.6,*r) for x,y,*r in l]
# paving at the foot of the steps (Hartley, ground 40.44), gateway threshold on the wall line
OBS+=q(1402,[(925,1040,96.4,-163.0,40.45,0,1)])
OBS+=[(1504,179,311,98.45,-190.0,40.30,0,1),(1504,256,311,98.45,-192.2,40.28,0,1)]
