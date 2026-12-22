import sys,pickle;sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/riverside/scripts')
from ov import *
exec(open('riverside/tmp/b.py').read().split("if __name__")[0].split('from ov import *')[1])
R=pickle.load(open('riverside/raw/bench.pkl','rb'))
def view(x0,y0,x1,y1,ppm,f):
    v=V(x0,y0,x1,y1,ppm,10,low(x0,y0,x1,y1,ppm,.15))
    for n,c in (('sidewalk',(255,160,60)),('retaining',(0,255,255)),('roadbed',(120,120,255))):
        for g,p in layer(n):
            if g.intersects(box(x0,y0,x1,y1)): v.line(g,c)
    for r in R:
        if x0<r[0]<x1 and y0<r[1]<y1:
            b=cv2.boxPoints(((r[0],r[1]),(r[2],r[3]),r[4]));v.line(np.vstack([b,b[:1]]),(255,255,255),2);v.txt(r[0]+1,r[1],f'{r[2]:.1f}')
    v.save(f)
a=list(map(float,sys.argv[1:6]));view(*a,sys.argv[6])
