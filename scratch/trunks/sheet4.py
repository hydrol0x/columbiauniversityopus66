# sheet4.py OUT W DIR... -- SEC ...: a row of film | DIR | DIR for every second of the tour (optional crop SEC:U,V,W,H in 4K pixels)
import sys,cv2,numpy as np,os
T='/tmp/claude-0/s/948675706019/scratchpad/trunks/'; a=sys.argv[1:]; k=a.index('--'); out,w=a[0],int(a[1]); D=a[2:k]; R=[]
for q in a[k+1:]:
    s,_,c=q.partition(':'); r=[]; ims=([T+f'sv/raw_{s}.jpg'] if os.path.exists(T+f'sv/raw_{s}.jpg') else [])+[f'{d}/tour_{s}.jpg' for d in D]
    for p in ims:
        i=cv2.imread(p)
        if c: x,y,W,H=[int(float(t)*i.shape[1]/3840) for t in c.split(',')]; i=i[max(0,y-H//2):y+H//2,max(0,x-W//2):x+W//2]
        r.append(i)
    h=int(w*r[0].shape[0]/r[0].shape[1]); R.append(np.hstack([cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA if i.shape[1]>w else cv2.INTER_CUBIC) for i in r]))
cv2.imwrite(out,np.vstack(R),[1,88])
