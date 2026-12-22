from synth import *
def h11(p): p=(p*.1031)%1; p*=p+33.33; p*=p+p; return p%1
r=np.random.default_rng(5); want=dict(slats=lambda S:h11(S*2.17)>.14 and h11(S*2.17)<.55 and h11(S*3.3)<.5 and .3<h11(S*6.31)<.8,roller=lambda S:.14<h11(S*2.17)<.55 and h11(S*3.3)>.5 and .3<h11(S*6.31)<.8,curt=lambda S:h11(S*2.17)>.9 and h11(S*1.93)>.7,room=lambda S:.55<h11(S*2.17)<.9 and h11(S*1.93)>.7 and h11(S*9.1)<.45,room2=lambda S:.55<h11(S*2.17)<.9 and h11(S*1.93)>.7 and h11(S*9.1)>.5)
w=[]
for i,(k,f) in enumerate(want.items()):
    while True:
        s=float(r.random())
        if f(s*911+1): break
    w.append(((i-2)*1.5,1.75,.6,1.0,s,0,'GLASS',1))
fr=scene((0.,-2.6,1.6),90,2,w,W=1600,H=720,fov=50); cv2.imwrite('y3.jpg',render(fr,refl=False,ev=1.6))
fr=scene((3.9,-1.0,1.6),118,2,w,W=1600,H=720,fov=60); cv2.imwrite('y4.jpg',render(fr,refl=False,ev=1.6))
