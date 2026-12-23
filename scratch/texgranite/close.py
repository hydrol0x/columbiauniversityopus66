from gl import *
m=campus(); r=lambda c,w=800,h=450: show(render(m,c,w,h)[0])
a=[r((6,-62.9,44.75,82,-38,50)),r((-6,-63.6,45.1,60,-20,55))]
w=Mesh(); w.quad((-2,-4,0),(12,-4,0),(12,0,0),(-2,0,0),'M_CONCRETE')
def wall(m,x0,x1,y,z0,z1,body,cap,t=.5,tc=(214,208,200),tb=(220,220,220)):
    m.tint=tb; m.quad((x0,y,z0),(x1,y,z0),(x1,y,z1-.14),(x0,y,z1-.14),body); m.tint=tc if not OLD else tb; m.quad((x0,y-.04,z1-.14),(x1,y-.04,z1-.14),(x1,y-.04,z1),(x0,y-.04,z1),cap); m.quad((x0,y-.04,z1),(x1,y-.04,z1),(x1,y+t,z1),(x0,y+t,z1),cap); m.quad((x0,y+t,z1-.14),(x1,y+t,z1-.14),(x1,y-.04,z1-.14),(x0,y-.04,z1-.14),cap); m.tint=(255,)*3
wall(w,-2,12,0,0,1.05,'M_STONEWALL','M_STONEWALL' if OLD else 'M_GRANITE'); wall(w,-2,12,1.5,0,4.2,'M_STONEWALL','M_STONEWALL' if OLD else 'M_GRANITE'); m=w
a+=[r((3,-4.5,1.6,70,-4,55)),r((3,-1.4,1.5,60,-30,50))]
m=Mesh(); m.tint=(233,199,216) if OLD else (192,170,168); m.stairs(-10,0,10,4,0,1.36,'M_STEPPINK'); m.tint=(120,92,94) if OLD else (172,152,152); m.quad((-10,4,1.36),(10,4,1.36),(10,4,3.2),(-10,4,3.2),'M_PINKGRANITE'); a+=[r((1,-1.5,1.5,75,-25,55))]
m=Mesh(); m.tint=(250,226,208); m.quad((-4,0,0),(8,0,0),(8,0,2.94),(-4,0,2.94),'M_GRANITE',ex=(128,0,255,98)); a+=[r((1,-1.6,1.6,75,-5,55))]
cv2.imwrite(sys.argv[1],np.vstack(a))
