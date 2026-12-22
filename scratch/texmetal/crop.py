import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'
# crop.py OUT H "sec x0 y0 x1 y1" ...   film crops side by side at height H
out=sys.argv[1]; H=int(sys.argv[2]); L=[]
for a in sys.argv[3:]:
    s,x0,y0,x1,y1=map(int,a.split()); i=cv2.imread(S+f'all/f_{s//2+1:04d}.jpg')[y0:y1,x0:x1]; k=H/i.shape[0]; i=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); cv2.putText(i,str(s),(8,24),0,.8,(0,255,255),2); L.append(i)
rows=[]; r=[]; w=0
for i in L:
    if w+i.shape[1]>2000 and r: rows.append(np.hstack(r)); r=[]; w=0
    r.append(i); w+=i.shape[1]
rows.append(np.hstack(r)); W=max(q.shape[1] for q in rows); cv2.imwrite(out,np.vstack([cv2.copyMakeBorder(q,0,0,0,W-q.shape[1],0) for q in rows]))
