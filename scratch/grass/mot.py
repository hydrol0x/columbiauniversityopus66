import cv2,numpy as np,sys
for D in sys.argv[1:]:
    im=lambda n:cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/grass/{D}/mo/{n}.jpg')
    a=[im(f's{k:02d}').astype(np.float32) for k in range(5,10)]; print(D,'still',round(np.mean([np.abs(a[i+1]-a[i])[130:].mean() for i in range(4)]),2))
    m=[im(f'm{k:02d}') for k in range(8,24)]
    for n in ((130,170),(170,230),(230,360)):
        d=[]
        for i in range(len(m)-1):
            A=cv2.cvtColor(m[i],cv2.COLOR_BGR2GRAY);B=cv2.cvtColor(m[i+1],cv2.COLOR_BGR2GRAY)
            fl=cv2.calcOpticalFlowFarneback(B,A,None,.5,4,21,4,7,1.5,0);h,w=A.shape;yy,xx=np.mgrid[0:h,0:w].astype(np.float32);W=cv2.remap(m[i],xx+fl[...,0],yy+fl[...,1],cv2.INTER_LINEAR);d.append(np.abs(W.astype(float)-m[i+1])[n[0]:n[1],20:-20].mean())
        print('  moving, rows',n,'mean',round(np.mean(d),2),'worst',round(max(d),2))
