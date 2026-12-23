import sys,cv2,numpy as np
R='/tmp/claude-0/s/948675706019/scratchpad/halls/r/'; o=sys.argv[1]; W=int(sys.argv[2]); n=int(sys.argv[3]); I=[]
for k in sys.argv[4:]:
    i=cv2.imread(k if '/' in k else R+k+'.jpg'); I.append(cv2.resize(i,(W,int(i.shape[0]*W/i.shape[1])),interpolation=cv2.INTER_AREA))
rows=[]
for a in range(0,len(I),n):
    r=I[a:a+n]; h=max(i.shape[0] for i in r); r=[cv2.copyMakeBorder(i,0,h-i.shape[0],0,4,cv2.BORDER_CONSTANT) for i in r]
    while len(r)<n: r.append(np.zeros_like(r[0]))
    rows.append(np.hstack(r))
cv2.imwrite(R+o+'.jpg',np.vstack(rows),[1,92])
