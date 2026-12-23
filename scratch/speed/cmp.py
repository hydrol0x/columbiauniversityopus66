# cmp.py NEWDIR [REFDIR]: mean and largest difference of 255 per view, share of pixels off by more than 8
import sys,glob,os,time,numpy as np
from PIL import Image
S='/tmp/claude-0/s/948675706019/scratchpad/speed/'; n=sys.argv[1]; r=sys.argv[2] if len(sys.argv)>2 else S+'ref'
W=[]
for f in sorted(glob.glob(r+'/*.jpg')):
    g=os.path.join(n,os.path.basename(f))
    if not os.path.exists(g): print(os.path.basename(f),'missing'); continue
    if os.path.getmtime(g)<time.time()-240: print(os.path.basename(f),'STALE picture, not compared'); continue
    a=np.asarray(Image.open(f),np.int16); b=np.asarray(Image.open(g),np.int16); d=np.abs(a-b)
    s=d.max(2); k=s[:s.shape[0]//16*16,:s.shape[1]//16*16].reshape(s.shape[0]//16,16,s.shape[1]//16,16).mean((1,3)); y,x=np.unravel_index(k.argmax(),k.shape)
    print('%-14s mean %.3f  bias %+.3f  >8: %.3f%%  max %3d  worst tile %.1f at (%d,%d)'%(os.path.basename(f)[:-4],d.mean(),(b-a).mean(),(s>8).mean()*100,s.max(),k.max(),x*16,y*16)); W.append(d.mean())
print('average mean difference %.4f, worst view %.4f'%(np.mean(W),max(W)))
