"""rc.py OUT.jpg [-c cols] [-h tileH] FILM:SEC,u,v,w[,h] ...  raw crops of the film, tiled, each scaled to the same height"""
import sys,cv2,numpy as np
R='/tmp/claude-0/s/948675706019/scratchpad/refvid/'; a=sys.argv[2:]; cols=3; H=620
while a[0][0]=='-': 
    if a[0]=='-c': cols=int(a[1])
    else: H=int(a[1])
    a=a[2:]
T=[]
for q in a:
    p=q.split(','); f,s=p[0].split(':'); im=cv2.imread(f'{R}{f}/f_{int(s)//2+1:04d}.jpg')
    if im is None: print('no',q); continue
    k=im.shape[1]/3840; 
    if len(p)==1: u,v,w,h=1920,1080,3840,2160
    else: u,v,w=map(float,p[1:4]); h=float(p[4]) if len(p)>4 else w*.75
    x0,x1,y0,y1=[int(max(0,t*k)) for t in (u-w/2,u+w/2,v-h/2,v+h/2)]; c=im[y0:y1,x0:x1]; r=H/c.shape[0]; c=cv2.resize(c,None,fx=r,fy=r,interpolation=cv2.INTER_CUBIC if r>1 else cv2.INTER_AREA)
    cv2.putText(c,p[0],(6,24),0,.8,(0,0,0),4); cv2.putText(c,p[0],(6,24),0,.8,(80,255,255),2); T.append(c)
rows=[T[i:i+cols] for i in range(0,len(T),cols)]; W=max(sum(t.shape[1]+4 for t in r) for r in rows); out=np.zeros((len(rows)*(H+4),W,3),np.uint8)
for j,r in enumerate(rows):
    x=0
    for t in r: out[j*(H+4):j*(H+4)+H,x:x+t.shape[1]]=t; x+=t.shape[1]+4
if out.shape[1]>1950: out=cv2.resize(out,None,fx=1950/out.shape[1],fy=1950/out.shape[1],interpolation=cv2.INTER_AREA)
cv2.imwrite(sys.argv[1],out,[1,90])
