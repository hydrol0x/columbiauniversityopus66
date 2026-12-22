import sys,json,cv2,numpy as np,glob,os
f,th,top=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); step=int(sys.argv[4]) if len(sys.argv)>4 else 1
D='/tmp/claude-0/s/948675706019/scratchpad/benches/det/'; S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
R=json.load(open(D+f+'.json'))[::step]; T=[]; TW,TH,NX,NY=316,216,6,5
for s,g in R:
    g=[k for k in g if k[0]>th and (k[3]-k[1])<1395 and (k[3]-k[1])>70]; g.sort(key=lambda k:-k[0]*min(1,(k[3]-k[1])/250)); g=g[:top]
    if not g: continue
    i=cv2.imread(f'{S}{f}/f_{s//2+1:04d}.jpg'); k0=i.shape[1]/3840
    for k in g:
        cx,cy,w,h=(k[1]+k[3])/2,(k[2]+k[4])/2,k[3]-k[1],k[4]-k[2]; W=max(w*1.35,h*1.35*TW/(TH-16),300); H=W*(TH-16)/TW; x0,y0=int((cx-W/2)*k0),int((cy-H/2)*k0); W2,H2=int(W*k0),int(H*k0); c=np.zeros((H2,W2,3),np.uint8); xa,ya=max(0,x0),max(0,y0); xb,yb=min(i.shape[1],x0+W2),min(i.shape[0],y0+H2); c[ya-y0:yb-y0,xa-x0:xb-x0]=i[ya:yb,xa:xb]
        t=np.zeros((TH,TW,3),np.uint8); t[16:]=cv2.resize(c,(TW,TH-16),interpolation=cv2.INTER_AREA if W2>TW else cv2.INTER_CUBIC); cv2.putText(t,f'{f}:{s} {cx:.0f},{cy:.0f} w{w:.0f} {k[0]:.2f}',(2,12),0,.42,(0,255,255),1,cv2.LINE_AA); T.append(t)
n=NX*NY; [os.remove(q) for q in glob.glob(f'{D}sh_{f}_*.jpg')]
for a in range(0,len(T),n):
    q=T[a:a+n]; q+=[np.zeros_like(T[0])]*(n-len(q)); cv2.imwrite(f'{D}sh_{f}_{a//n:02d}.jpg',np.vstack([np.hstack(q[r*NX:r*NX+NX]) for r in range(NY)]),[1,88])
print(len(T),'tiles',(len(T)+n-1)//n,'sheets')
