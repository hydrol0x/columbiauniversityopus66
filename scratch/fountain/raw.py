# raw.py OUT W H  film:sec:u:v[:w] ... : contact sheet of raw film cut-outs, each scaled to W wide
import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
o,W,H,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); t=[]
for a in sys.argv[5:]:
    f,s,u,v,w=a.split(':'); s,u,v,w=map(int,(s,u,v,w)); i=cv2.imread(S+f'{f}/f_{s//2+1:04d}.jpg'); 
    if i is None: print('none',a); continue
    if i.shape[1]!=3840: i=cv2.resize(i,(3840,2160))
    h=w*H//W; x=min(max(0,u-w//2),3840-w); y=min(max(0,v-h//2),max(0,2160-h)); c=cv2.resize(i[y:y+h,x:x+w],(W,H),interpolation=cv2.INTER_AREA if w>W else cv2.INTER_CUBIC); cv2.putText(c,f'{f}:{s} {x},{y} x{w/W:.2f}',(8,24),0,.7,(0,0,0),4); cv2.putText(c,f'{f}:{s} {x},{y} x{w/W:.2f}',(8,24),0,.7,(0,255,255),2); t.append(c)
while len(t)%n: t.append(np.zeros((H,W,3),np.uint8))
cv2.imwrite(o,np.vstack([np.hstack(t[k:k+n]) for k in range(0,len(t),n)]),[1,90])
