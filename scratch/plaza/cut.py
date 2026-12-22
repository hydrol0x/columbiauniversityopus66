# cut.py OUT.jpg DIR VIEW U V W [H]  [VIEW U V W H ...] : film | ours from cached 4K; W<1000 upscaled so each half is about 950
import sys,cv2,numpy as np
P='/tmp/claude-0/s/948675706019/scratchpad/plaza/'; o,d=sys.argv[1:3]; q=sys.argv[3].replace(':','_'); U,V,W=map(int,sys.argv[4:7]); H=int(sys.argv[7]) if len(sys.argv)>7 else W*3//4
x=min(max(0,U-W//2),3840-W); y=min(max(0,V-H//2),max(0,2160-H)); r=[]
for n in ([P+'film/'+q+'.jpg']+[P+k+'/'+q+'.jpg' for k in d.split(',') if k]):
    i=cv2.imread(n)[y:y+H,x:x+W]; r.append(i)
t=950/W; stack=np.vstack if W/H>2.2 else np.hstack
if W/H>2.2: t=1900/W
r=[cv2.resize(i,None,fx=t,fy=t,interpolation=cv2.INTER_AREA if t<1 else cv2.INTER_CUBIC) for i in r]; cv2.imwrite(o,stack(r),[1,93])
