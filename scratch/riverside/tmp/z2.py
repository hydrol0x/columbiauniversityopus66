import sys;sys.path.insert(0,'riverside/scripts')
from ov import *
Pt=np.load('riverside/raw/seat.npy');R=json.load(open('riverside/out/riverside.json'));out=[]
for (y0,y1) in((130,226),(34,130),(-380,-284)):
    b=(-366,y0,-342,y1) if y0>0 else (-380,y0,-356,y1);p=18;W=int(24*p);I=np.full((int((y1-y0)*p),W,3),30,np.uint8);v=V(*b,p,5,I);o=V(*b,p,5)
    m=(Pt[:,0]>b[0])&(Pt[:,0]<b[2])&(Pt[:,1]>b[1])&(Pt[:,1]<b[3])
    for q in R['paths']:
        g=shapely.Polygon(q['rings'][0],q['rings'][1:])
        if g.intersects(box(*b)): v.line(g,(200,200,0),1);o.line(g,(200,200,0),1)
    for x,y,h in Pt[m]: v.pt(x,y,(0,255,0) if h<.55 else (0,160,255) if h<.8 else (0,0,255),2)
    for q in R['benches']:
        a=np.radians(q['yaw']);d=np.array([np.cos(a),np.sin(a)])*q['len']/2;c=np.array([q['x'],q['y']]);v.line(np.array([c-d,c+d]),(255,255,255),2)
    v.save('riverside/tmp/_1.jpg');o.save('riverside/tmp/_2.jpg')
    out+=[np.rot90(cv2.imread('riverside/tmp/_1.jpg'),-1),np.rot90(cv2.imread('riverside/tmp/_2.jpg'),-1)]
cv2.imwrite('riverside/tmp/a.jpg',np.vstack(out))
