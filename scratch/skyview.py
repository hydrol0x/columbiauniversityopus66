import zlib,struct,numpy as np
from PIL import Image
o=[]
for n in ['overcast','golden','clear','dusk','summer']:
    d=open(f'assets/bake/sky_{n}.pak','rb').read(); sz,st=struct.unpack('II',d[:8]); t=np.frombuffer(zlib.decompress(d[8:]),np.uint8).reshape(st,-1); t=np.cumsum(t,axis=1,dtype=np.uint8).T.copy().tobytes(); w,h=struct.unpack('ii',t[:8]); u=np.frombuffer(t[8:],np.uint32).reshape(h,w)
    s=np.ldexp(1.0,(u>>27).astype(int)-24); c=np.stack([(u&511)*s,(u>>9&511)*s,(u>>18&511)*s],-1)
    # rectilinear view: azimuth centre 90 deg (north), fov 90x~55, pitch 22
    W,H=620,350
    row=[]
    for az in (90,-100,180):
        x,y=np.meshgrid(np.linspace(-1,1,W),np.linspace(.565,-.565,H)); p=np.radians(24); a=np.radians(az); fx=np.cos(p)-y*np.sin(p); z=np.sin(p)+y*np.cos(p); n_=np.sqrt(fx**2+z**2+x**2); el=np.arcsin(z/n_); A=a-np.arctan2(x,fx); U=((A/(2*np.pi)+.5)%1)*w; V=np.sqrt(np.clip(el,0,None)/(np.pi/2))*h
        im=c[np.clip(V.astype(int),0,h-1),U.astype(int)%w]; im[el<0]=0; row.append(im)
    r=np.concatenate(row,1); e=.35/np.median(r[r>0]); r=1-np.exp(-r*e*1.5); o.append((np.clip(r,0,1)**(1/2.2)*255).astype(np.uint8))
Image.fromarray(np.concatenate(o,0)).save('shots/sky.jpg',quality=88)
