# cmp.py A B [OUT]: mean and largest difference of 255 per view (png), share of pixels off by more than 3 and 8, worst 16x16 tile; OUT: picture of the worst places, A | B | difference x8
import sys,glob,os,numpy as np
from PIL import Image
a,b=sys.argv[1:3]; W=[]; bad=[]
for f in sorted(glob.glob(a+'/*.png')):
    g=os.path.join(b,os.path.basename(f))
    if not os.path.exists(g): print(os.path.basename(f),'missing'); continue
    A=np.asarray(Image.open(f),np.int16)[:,:,:3]; B=np.asarray(Image.open(g),np.int16)[:,:,:3]; d=np.abs(A-B); s=d.max(2); H,Wd=s.shape
    k=s[:H//16*16,:Wd//16*16].reshape(H//16,16,Wd//16,16).mean((1,3)); y,x=np.unravel_index(k.argmax(),k.shape)
    print('%-14s mean %.3f bias %+.3f  >3: %.2f%% >8: %.3f%%  >24: %.4f%% max %3d  worst tile %.1f at (%d,%d)'%(os.path.basename(f)[:-4],d.mean(),(B-A).mean(),(s>3).mean()*100,(s>8).mean()*100,(s>24).mean()*100,s.max(),k.max(),x*16,y*16)); W.append(d.mean()); bad.append((k.max(),A,B,x*16,y*16,os.path.basename(f)))
print('average mean %.4f, worst %.4f'%(np.mean(W),max(W)))
if len(sys.argv)>3:
    bad.sort(key=lambda t:-t[0]); R=[]
    for v,A,B,x,y,n in bad[:int(sys.argv[4]) if len(sys.argv)>4 else 6]:
        x0=min(max(0,x-72),A.shape[1]-160); y0=min(max(0,y-42),A.shape[0]-100); c=lambda I:np.asarray(Image.fromarray(np.uint8(np.clip(I[y0:y0+100,x0:x0+160],0,255))).resize((640,400),0)); R.append(np.hstack([c(A),c(B),c(np.abs(A-B)*8)])); print('row',n,x,y)
    Image.fromarray(np.vstack(R)).save(sys.argv[3],quality=88)
