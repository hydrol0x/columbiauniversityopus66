import sys,json,numpy as np,cv2
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
from frame import *
X0,Y0,T=991600,230200,1024
_c2={}
def tile(ix,iy):
    if (ix,iy) not in _c2: _c2[(ix,iy)]=cv2.imread(f'ortho/o_{ix}_{iy}.jpg')
    return _c2[(ix,iy)]
def mosaic():
    import os
    if os.path.exists('ortho/m.npy'): return np.load('ortho/m.npy',mmap_mode='r')
    M=np.zeros((8*2048,6*2048,3),np.uint8)
    for iy in range(8):
        for ix in range(6): M[(7-iy)*2048:(8-iy)*2048,ix*2048:(ix+1)*2048]=tile(ix,iy)
    np.save('ortho/m.npy',M);return np.load('ortho/m.npy',mmap_mode='r')
def crop(x0,y0,x1,y1,ppm):
    M=mosaic();w,h=int((x1-x0)*ppm),int((y1-y0)*ppm)
    xs=x0+(np.arange(w)+.5)/ppm;ys=y1-(np.arange(h)+.5)/ppm;gx,gy=np.meshgrid(xs,ys)
    X,Y=loc2sp(gx,gy);u=(X-X0)*2-.5;v=(8*T-(Y-Y0))*2-.5
    a,b,c,d=int(max(0,u.min()-2)),int(max(0,v.min()-2)),int(u.max()+3),int(v.max()+3)
    return cv2.remap(np.ascontiguousarray(M[b:d,a:c]),(u-a).astype(np.float32),(v-b).astype(np.float32),cv2.INTER_CUBIC)
def grid(I,x0,y0,x1,y1,ppm,st):
    I=I.copy()
    for g in np.arange(np.ceil(x0/st)*st,x1,st):
        u=int((g-x0)*ppm);cv2.line(I,(u,0),(u,I.shape[0]),(0,255,255),1);cv2.putText(I,f'{g:g}',(u+2,12),0,.42,(0,255,255),1)
    for g in np.arange(np.ceil(y0/st)*st,y1,st):
        v=int((y1-g)*ppm);cv2.line(I,(0,v),(I.shape[1],v),(255,255,0),1);cv2.putText(I,f'{g:g}',(2,v-3),0,.42,(255,255,0),1)
    return I
if __name__=='__main__':
    x0,y0,x1,y1,ppm,st=map(float,sys.argv[1:7]);I=grid(crop(x0,y0,x1,y1,ppm),x0,y0,x1,y1,ppm,st)
    if len(sys.argv)>8:
        for f in json.load(open('raw/elevation.geojson'))['features']:
            x,y=ll2loc(*f['geometry']['coordinates'][:2])
            if x0<x<x1 and y0<y<y1:
                p=(int((x-x0)*ppm),int((y1-y)*ppm));c={'3000':(255,255,255),'3020':(80,80,255)}.get(f['properties']['feat_code'],(0,255,0))
                cv2.circle(I,p,2,c,-1);cv2.putText(I,f"{float(f['properties']['elevation'])*.3048:.1f}",(p[0]+3,p[1]+4),0,.38,c,1)
    cv2.imwrite(sys.argv[7],I)
