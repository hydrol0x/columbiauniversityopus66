import sys,cv2,numpy as np   # fo.py OUT FOLDER H "sec x0 y0 x1 y1".. film | ours crops
S='/tmp/claude-0/s/948675706019/scratchpad/'; o,F,H=sys.argv[1],sys.argv[2],int(sys.argv[3]); R=[]
for a in sys.argv[4:]:
    s,x0,y0,x1,y1=[int(v) for v in a.split()]; im=cv2.imread(f'{F}/{s:04d}.png'); f=lambda x:cv2.resize(x[y0:y1,x0:x1],(int((x1-x0)*H/(y1-y0)),H),interpolation=cv2.INTER_CUBIC); t=np.hstack([f(im[:,:640]),f(im[:,640:])]); cv2.putText(t,str(s),(5,18),0,.6,(0,255,255),1); R.append(t)
rows=[]; r=[]; w=0
for t in R:
    if w+t.shape[1]>1950 and r: rows.append(r); r=[]; w=0
    r.append(t); w+=t.shape[1]
rows.append(r); W=max(sum(t.shape[1] for t in r) for r in rows); cv2.imwrite(o,np.vstack([np.pad(np.hstack(r),((0,0),(0,W-sum(t.shape[1] for t in r)),(0,0))) for r in rows]),[1,92])
