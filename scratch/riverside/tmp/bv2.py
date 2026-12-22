import sys,pickle;sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/riverside/scripts')
from ov import *
exec(open('riverside/tmp/b.py').read().split("if __name__")[0].split('from ov import *')[1])
R=pickle.load(open('riverside/raw/bench2.pkl','rb'))
x0,y0,x1,y1,ppm=map(float,sys.argv[1:6])
v=V(x0,y0,x1,y1,ppm,10,low(x0,y0,x1,y1,ppm,.15))
for n,c in (('sidewalk',(255,160,60)),('retaining',(0,255,255)),('roadbed',(120,120,255))):
    for g,p in layer(n):
        if g.intersects(box(x0,y0,x1,y1)): v.line(g,c)
for r in R:
    if x0<r['x']<x1 and y0<r['y']<y1:
        b=cv2.boxPoints(((r['x'],r['y']),(2.3,.75),r['a']));v.line(np.vstack([b,b[:1]]),(255,255,255) if r['df']<=15 else (90,90,90),1);v.txt(r['x']+.8,r['y'],f"{r['s']:.0f}")
v.save(sys.argv[6])
