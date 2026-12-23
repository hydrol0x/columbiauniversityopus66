# python3 cmp.py OUT dirA[,dirB] name,name cols width : film (for f####) and renders side by side
import sys,cv2,numpy as np,os
V=os.path.dirname(os.path.abspath(__file__)); out,ds,ns,w=sys.argv[1],sys.argv[2].split(','),sys.argv[3].split(','),int(sys.argv[4]) if len(sys.argv)>4 else 640; h=w*9//16; R=[]
for n in ns:
    r=[]
    if n[0]=='f' and n[1:].isdigit(): r.append((cv2.imread(f'{V}/../all/f_{int(n[1:])//2+1:04d}.jpg'),'film '+n[1:]))
    for d in ds:
        p=[f'{V}/{d}/{n}.{e}' for e in ('png','jpg')]; p=[q for q in p if os.path.exists(q)]; r.append((cv2.imread(p[0]) if p else None,d+' '+n))
    r=[cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA if i.shape[1]>w else cv2.INTER_CUBIC) if i is not None else np.zeros((h,w,3),np.uint8) for i,_ in r] if False else [cv2.putText(cv2.resize(i if i is not None else np.zeros((h,w,3),np.uint8),(w,h),interpolation=cv2.INTER_AREA),t,(8,h-10),0,.5,(0,255,255),1,cv2.LINE_AA) for i,t in r]
    R.append(np.hstack(r))
m=max(i.shape[1] for i in R); cv2.imwrite(out,np.vstack([np.pad(i,((0,0),(0,m-i.shape[1]),(0,0))) for i in R]),[1,88])
