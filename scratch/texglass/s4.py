from synth import *
f32=np.float32
def h11(p):
    p=f32(p); p=f32(p*f32(.1031)); p=f32(p-np.floor(p)); p=f32(p*(p+f32(33.33))); p=f32(p*(p+p)); return float(p-np.floor(p))
r=np.random.default_rng(int(sys.argv[1])); w=[]
for i in range(5):
    while True:
        s=float(f32(r.random())); S=s*911+1
        if h11(S*2.17)>.9 if i<3 else (h11(S*2.17)<.55 and h11(S*3.3)<.5): break
    print(i,h11(S*2.17)); w.append(((i-2)*1.5,1.75,.6,1.0,s,0,'GLASS',1))
fr=scene((0.,-3.4,1.6),90,2,w,W=1600,H=720,fov=50); cv2.imwrite('y5.jpg',render(fr,refl=False,ev=2.4))
