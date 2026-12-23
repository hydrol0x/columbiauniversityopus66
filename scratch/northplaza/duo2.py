# duo2.py OUT PXM GRID SEC,X0,Y0,X1,Y1[,tags] ...: like duo.py, own window for each view, level = camera - 1.58, my own cameras first
import sys,cv2,numpy as np; import plan; from g4 import *
for k in PM: PT[k]=PM[k]
import json,os
PT.update(json.load(open("fit4.json")) if os.path.exists("fit4.json") else {})
plan.PT=PT; a=sys.argv; k,g=float(a[2]),float(a[3]); R=[]
for q in a[4:]:
    f=q.split(','); s=f[0]; x0,y0,x1,y1=map(float,f[1:5]); r=[]; z=float(f[6]) if len(f)>6 else PT[s][2]-1.58
    for t in ['film']+([] if f[5:6]==['-'] else f[5].split('+') if len(f)>5 else ['b']):
        o=plan.warp(s,x0,y0,x1,y1,z,k,t,40); cv2.putText(o,s+' '+t+f' z{z:.2f}',(26,30),0,.6,(0,255,255),2)
        for x in np.arange(np.ceil(x0/g)*g,x1,g): u=int((x-x0)*k); cv2.line(o,(u,0),(u,8),(0,255,255),1); cv2.putText(o,f'{x:g}',(u+2,o.shape[0]-4),0,.4,(0,255,255),1)
        for y in np.arange(np.ceil(y0/g)*g,y1,g): w=int((y1-y)*k); cv2.line(o,(0,w),(8,w),(0,255,255),1); cv2.putText(o,f'{y:g}',(10,w+4),0,.4,(0,255,255),1)
        r+=[o,np.full((o.shape[0],4,3),255,'u1')]
    R.append(np.hstack(r))
M=max(r.shape[1] for r in R); cv2.imwrite(a[1],np.vstack([cv2.copyMakeBorder(r,0,4,0,M-r.shape[1],cv2.BORDER_CONSTANT,value=(255,255,255)) for r in R]),[1,90]); print(M,[r.shape for r in R])
