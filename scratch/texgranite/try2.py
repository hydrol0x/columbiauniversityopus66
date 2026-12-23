from gl import *
m=campus(); a=[]
for c in ((-17,-62.4,45.0,6,-16,55),(6,-62.6,44.5,80,-45,50)): a.append(show(render(m,c,800,450)[0]))
w=Mesh(); w.quad((-2,-4,0),(12,-4,0),(12,0,0),(-2,0,0),'M_CONCRETE')
def wall(m,x0,x1,y,z0,z1,body,cap,t=.5,tc=(214,208,200),tb=(220,220,220)):
    m.tint=tb; m.quad((x0,y,z0),(x1,y,z0),(x1,y,z1-.14),(x0,y,z1-.14),body); m.tint=tc; m.quad((x0,y-.04,z1-.14),(x1,y-.04,z1-.14),(x1,y-.04,z1),(x0,y-.04,z1),cap); m.quad((x0,y-.04,z1),(x1,y-.04,z1),(x1,y+t,z1),(x0,y+t,z1),cap); m.quad((x0,y+t,z1-.14),(x1,y+t,z1-.14),(x1,y-.04,z1-.14),(x0,y-.04,z1-.14),cap); m.tint=(255,)*3
wall(w,-2,12,0,0,1.05,'M_STONEWALL','M_GRANITE'); wall(w,-2,12,1.5,0,4.2,'M_STONEWALL','M_GRANITE'); 
w.tint=(172,146,152); w.quad((12,-4,-.1),(12,3,-.1),(12,3,2.2),(12,-4,2.2),'M_PINKGRANITE'); w.tint=(255,)*3
w.quad((-2,-2.6,.15),(12,-2.6,.15),(12,-2.45,.15),(-2,-2.45,.15),'M_GRANITE'); w.quad((-2,-2.6,0),(12,-2.6,0),(12,-2.6,.15),(-2,-2.6,.15),'M_GRANITE')
for c in ((3,-5.5,1.6,70,-6,55),(5,-2.2,1.3,60,-12,50),(8,-1.8,1.5,-10,-12,50),(3,-1.4,1.5,60,-35,50)): a.append(show(render(w,c,800,450)[0]))
cv2.imwrite('t1.jpg',np.vstack([np.hstack(a[k:k+2]) for k in range(0,6,2)]))
u=Mesh(); u.tint=(188,157,165); u.stairs(-10,0,10,4,0,1.36,'M_STEPPINK'); b=[show(render(u,c,800,450)[0]) for c in ((1,-3,1.6,80,-22,55),(1,-1.6,1.4,60,-42,50))]; cv2.imwrite('t4.jpg',np.hstack(b))
