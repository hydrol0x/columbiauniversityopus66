# v.py OUT FILM SEC [U V W [H]] ... : cut-outs of frames side by side, for looking only
import cv2,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
a=sys.argv[1:]; out=a.pop(0); W=int(a.pop(0)) if a[0].isdigit() else 1900
f=a[0]; ims=[]
for q in a[1:]:
    p=q.split(','); s=int(p[0]); i=cv2.imread(f'{S}{f}/f_{s//2+1:04d}.jpg')
    if len(p)>1:
        u,v,w=map(int,p[1:4]); h=int(p[4]) if len(p)>4 else w*9//16; x=min(max(0,u-w//2),i.shape[1]-w); y=min(max(0,v-h//2),i.shape[0]-h); i=i[y:y+h,x:x+w]
    ims.append(i)
n=len(ims); w=W//(1 if n==1 else 2 if n<=4 else 3); c=W//w; r=[]
for k in range(0,n,c):
    row=[cv2.resize(i,(w,int(i.shape[0]*w/i.shape[1])),interpolation=cv2.INTER_AREA) for i in ims[k:k+c]]; h=max(i.shape[0] for i in row); row=[np.pad(i,((0,h-i.shape[0]),(0,0),(0,0))) for i in row]
    while len(row)<c: row.append(np.zeros((h,w,3),np.uint8))
    r.append(np.hstack(row))
cv2.imwrite(out,np.vstack(r),[1,92])
