# rect.py OUT frame x0orAxis ... wall plane: W tower x=265.9 ; coordinates along = -y (seen from the west: left = north)
import cv2,json,numpy as np,sys
from proj import px
C=json.load(open('cams.json'))
def west(s,X,yL,yR,z0,z1,ppm):      # wall x = X seen from the west: left end yL (north) to yR (south)
    im=cv2.imread(f'und/tour{s}.jpg'); w,h=int((yL-yR)*ppm),int((z1-z0)*ppm); u,v=np.meshgrid((np.arange(w)+.5)/ppm,(np.arange(h)+.5)/ppm); Q=np.stack([np.full(u.size,X),yL-u.ravel(),z1-v.ravel()],1); m=(px(C[str(s)],Q)-.5).reshape(h,w,2).astype(np.float32); return cv2.remap(im,m[...,0],m[...,1],cv2.INTER_CUBIC)
def ruler(r,yL,z1,ppm,st=5,minor=1):
    r=r.copy(); h,w=r.shape[:2]
    for y in np.arange(np.floor(yL/minor)*minor,yL-w/ppm,-minor): u=int((yL-y)*ppm); big=abs(y/st-round(y/st))<1e-6; cv2.line(r,(u,0),(u,16 if big else 7),(0,255,255),1); big and cv2.putText(r,f'{y:g}',(u+2,14),0,.42,(0,255,255),1)
    for z in np.arange(np.floor(z1/minor)*minor,z1-h/ppm,-minor): v=int((z1-z)*ppm); big=abs(z/st-round(z/st))<1e-6; cv2.line(r,(0,v),(16 if big else 7,v),(0,255,255),1); big and cv2.putText(r,f'{z:g}',(2,v-2),0,.42,(0,255,255),1)
    return r
if __name__=='__main__':
    s=sys.argv[2]; X,yL,yR,z0,z1,ppm=map(float,sys.argv[3:9]); cv2.imwrite(sys.argv[1],ruler(west(s,X,yL,yR,z0,z1,ppm),yL,z1,ppm),[1,94])
