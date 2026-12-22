import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'; o=sys.argv[1]; n=int(sys.argv[2]); W=1900//n; t=[]
for q in sys.argv[3:]:
    f,s=q.split(':'); a=s.split('-'); r=range(int(a[0]),int(a[-1])+1,int(a[2]) if len(a)>2 else 2) if len(a)>1 else [int(s)]
    if len(a)==3: r=range(int(a[0]),int(a[1])+1,int(a[2]))
    for k in r:
        i=cv2.imread(f'{S}{f}/f_{k//2+1:04d}.jpg')
        if i is None: continue
        i=cv2.resize(i,(W,W*9//16),interpolation=cv2.INTER_AREA); cv2.putText(i,f'{f}:{k}',(6,22),0,.7,(0,0,0),4); cv2.putText(i,f'{f}:{k}',(6,22),0,.7,(0,255,255),2); t.append(i)
while len(t)%n: t.append(np.zeros_like(t[0]))
cv2.imwrite(o,np.vstack([np.hstack(t[i:i+n]) for i in range(0,len(t),n)]),[1,90])
