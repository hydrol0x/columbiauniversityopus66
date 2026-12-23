# pcmp.py NEW REF [KEEPDIR names..]: lossless pictures /dev/shm/sp_NEW against /dev/shm/sp_REF
import sys,glob,os,numpy as np
from PIL import Image
n,r='/dev/shm/sp_'+sys.argv[1],'/dev/shm/sp_'+sys.argv[2]; W=[]; keep=sys.argv[3:]
S='/tmp/claude-0/s/948675706019/scratchpad/speed/new/'; os.makedirs(S,exist_ok=True)
print('%s against %s'%(sys.argv[1],sys.argv[2]))
for f in sorted(glob.glob(r+'/*.png')):
    b=os.path.basename(f); g=n+'/'+b
    if not os.path.exists(g) : print(b,'missing'); continue
    A=Image.open(f);B=Image.open(g); a=np.asarray(A,np.int16); c=np.asarray(B,np.int16); d=np.abs(a-c); s=d.max(2); k=s[:s.shape[0]//16*16,:s.shape[1]//16*16].reshape(s.shape[0]//16,16,s.shape[1]//16,16).mean((1,3)); y,x=np.unravel_index(k.argmax(),k.shape)
    print('%-14s mean %.3f  bias %+.3f  same %.1f%%  >3: %.3f%%  >8: %.3f%%  max %3d  worst tile %.1f at (%d,%d)  age %ds'%(b[:-4],d.mean(),(c-a).mean(),(s==0).mean()*100,(s>3).mean()*100,(s>8).mean()*100,s.max(),k.max(),x*16,y*16,abs(os.path.getmtime(g)-os.path.getmtime(f)))); W.append(d.mean())
    if b[:-4] in keep: A.save(S+b[:-4]+'_ref.png'); B.save(S+b[:-4]+'_new.png')
print('average mean difference %.4f, worst view %.4f'%(np.mean(W),max(W)))
