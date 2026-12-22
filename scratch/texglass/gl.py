# gl.py OUT RSDIR MAT secs : film | ours cut round the biggest patch of a material
import cv2,numpy as np,sys,re,os
o,D,mn=sys.argv[1:4]; names=[n for n in re.findall(r'M_[A-Z0-9_]+',re.search(r'enum Mat[^{]*\{(.*?)\}',open(os.environ['REPO']+'/src/world.h').read(),re.S).group(1)) if n!='M_LAYERS']; m=names.index(mn); R=[]
for s in sys.argv[4:]:
    i=cv2.imread(f'{D}/{int(s):04d}.png'); n=np.load(f'{D}/{int(s):04d}.npz'); k=((n['id'][...,0].astype(int)-1)==m).astype(np.float32); b=cv2.boxFilter(k,-1,(200,140)); b[:70]=0;b[-70:]=0;b[:,:100]=0;b[:,-100:]=0; y,x=np.unravel_index(b.argmax(),b.shape)
    a=np.hstack([i[y-70:y+70,x-100:x+100],i[y-70:y+70,640+x-100:640+x+100]]); a=cv2.resize(a,(900,315),interpolation=cv2.INTER_CUBIC); cv2.putText(a,s,(5,20),0,.6,(0,255,255),2); R.append(a)
if len(R)%2: R.append(R[-1]*0)
cv2.imwrite(o,np.vstack([np.hstack(R[j:j+2]) for j in range(0,len(R),2)]),[1,90])
