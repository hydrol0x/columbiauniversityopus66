from ph3 import *
p=np.load('ph3.npy'); c=Cam(p)
for yc in (.25,.3,.35,.42):
    us=[3021,3254.5,3522,3741]
    f=lambda q:[c.proj([(q[0],y,55)])[0,0]-u for y,u in zip((yc-q[1],yc-q[2],yc+q[2],yc+q[1]),us)]
    s=least_squares(f,[-67,4.8,1.8])
    g=lambda q:[c.proj([(q[0],y,55)])[0,0]-u for y,u in zip((yc-q[1],yc+q[1]),(2996,3799))]
    t=least_squares(g,[-66.7,5.2])
    e=lambda q:[c.proj([(q[0],y,55)])[0,0]-u for y,u in zip((yc-q[1],yc+q[1]),(2970,3885))]
    k=least_squares(e,[-66.2,5.8])
    print(yc,'cols',s.x,np.round(s.fun,1),'arch',t.x,'cornice',k.x)
