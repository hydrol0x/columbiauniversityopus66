import sys; from synth import *
def code(kind,drop,height): return (kind+1)+256*round(drop/.05)+65536*round(height/.05)
def h11(p): p=(p*.1031)%1; p*=p+33.33; p*=p+p; return p%1
def seedfor(k,lit=True):
    r=np.random.default_rng(k)
    while True:
        s=float(r.random()); S=s*911+1
        if .57<h11(S*2.17)<.88 and ((h11(S*1.93)>.93) if lit else h11(S*1.93)<.5): return s
w=[]
which=sys.argv[2]
if which=='mudd':
    for i in range(-2,3): w+= [(i*1.75,1.25,.84,1.0,seedfor(i+9),code(2,1.35,3.3),'GLASS',1),(i*1.75,2.72,.84,.42,seedfor(i+9),code(2,2.8,3.3),'GLASS',1)]
    cam=(1.5,-4,1.6); a=(100,3)
if which=='lob3':
    for i in range(-2,4): w+= [(i*2.75,1.9,1.3,1.6,seedfor(i+9),code(3,1.9,4.2),'GLASS',1)]
    cam=(1.5,-5,1.4); a=(100,5)
if which=='lit':
    for j in range(2):
        for i in range(-4,5): w.append((i*2.0,1.5+3.6*j,.7,1.1,seedfor(i+9+j*20),0,'GLASS',1))
    cam=(0,-6,1.7); a=(90,14)
if which in('lib','lobby'):
    w=[(0,51.4,8,1.65,.5,0,'LITROOM',0)]; cam=(0,-6,50.6); a=(90 if which=='lib' else 70,4)
fr=scene(cam,a[0],a[1],w,fov=62); cv2.imwrite(sys.argv[1],render(fr,refl=len(sys.argv)<4))
