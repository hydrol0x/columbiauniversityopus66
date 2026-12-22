# gl.py OUT MATID,.. SEC..: crop of the largest region of a material in each frame, film | ours
import cv2,numpy as np,sys,os,re
F=os.environ.get('FULL','full/'); names=[]
for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open('/home/user/columbiauniversityopus66/src/world.h').read()),re.S).group(1).split(','):
    n=t.strip().split('=')[0].strip()
    if n and n not in('M_LAYERS','M_COUNT'): names.append(n)
out=sys.argv[1]; ms=[names.index('M_'+m) for m in sys.argv[2].split(',')]; R=[]
for s in map(int,sys.argv[3:]):
    i=cv2.imread(F+f'{s:04d}.png'); ids=np.load(F+f'{s:04d}.npz')['id']; ids=(ids[...,0] if ids.ndim==3 else ids).astype(int)-1; m=np.isin(ids,ms).astype(np.float32)
    b=cv2.boxFilter(m,-1,(200,112),normalize=True,borderType=cv2.BORDER_CONSTANT); y,x=np.unravel_index(b.argmax(),b.shape); x=min(max(x,100),540); y=min(max(y,56),304)
    r=np.hstack([cv2.resize(i[y-56:y+56,q+x-100:q+x+100],(480,269),interpolation=cv2.INTER_CUBIC) for q in (0,640)]); cv2.putText(r,str(s),(5,20),0,.6,(0,255,255),2); R.append(r)
if len(R)%2: R.append(np.zeros_like(R[0]))
cv2.imwrite(out,np.vstack([np.hstack(R[k:k+2]) for k in range(0,len(R),2)]))
