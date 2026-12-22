from ph3 import *
p=np.load('ph3.npy'); c=Cam(p)
def ch(u,x0=-77.47,y0=-5.96):
    s=least_squares(lambda t:[c.proj([(x0-t[0],y0-t[0],52)])[0,0]-u],[1.]); return s.x[0]
for u in (2553,2545,2520,2500,2490,2424,2417,2345,2340): t=ch(u); print(u,'t',round(t,2),'len',round(t*1.414,2),'pt',(round(-77.47-t,2),round(-5.96-t,2)))
for ys in (-7.9,-8.0,-8.1,-8.2,-8.3,-8.4): print(ys,c.on(1,ys,2338,2500)[0],c.on(1,ys,2311,2500)[0],[ (round(c.on(0,c.on(1,ys,2311,2500)[0],2296,2500)[1],2))])
print([c.proj([q])[0] for q in ((-77.47,-5.96,52),(-68.68,-5.96,52))])
