import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/lewisohn'); os.chdir('/tmp/claude-0/s/948675706019/scratchpad/lewisohn')
import numpy as np,cv2; from ph import proj,onx
p=np.load('ph.npy'); print('cam',np.round(p,2)); O='/tmp/claude-0/s/948675706019/scratchpad/mathhall/'
im=cv2.imread('../refs/mathematics/loc_3c07942_from_west_1907.tif'); print(im.shape)
x0,x1,y0,y1=1400,2500,1330,2060; S=1.75; c=cv2.resize(im[y0:y1,x0:x1],None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC); d=c.copy(); ZF=float(sys.argv[1]) if len(sys.argv)>1 else 47.7
def P(s,z,out=0): q=proj((-117.36-out,63.35-s,ZF+z),p)[0][0]; return (int((q[0]-x0)*S),int((q[1]-y0)*S))
def L(a,b,col): cv2.line(d,P(*a),P(*b),col,1,cv2.LINE_AA)
r=-.3; W=45.54; h=lambda s:0 if (s<10.9 or s>W-10.9) else r
for z,o,col in ((0,.2,(0,0,255)),(-.8,.56,(0,0,255)),(-2.05,.5,(0,0,255)),(14.82,0,(0,255,255)),(15.95,.1,(0,255,255)),(18.46,0,(255,255,0)),(19.02,.5,(255,255,0)),(19.27,.6,(0,255,0)),(19.6,.55,(0,255,0))): L((0,z,o),(W,z,o),col)
sill=[0,5.8,11.14,16.07]; high=[3.54,3.27,2.89,1.98]; wide=[1.71,1.6,1.49,1.3]
B=[(3.3,'W'),(7.62,'W'),(12.45,'N'),(15.13,'P'),(17.8,'N'),(22.77,'C')]; B+= [(W-s,k) for s,k in B[:-1]]
for s,k in B:
    for t in range(4):
        w=wide[t] if k!='N' else 1.03
        if k=='C' and t==3: continue
        z0,z1=sill[t],sill[t]+high[t]; a=[(s-w/2,z0,h(s)),(s+w/2,z0,h(s)),(s+w/2,z1,h(s)),(s-w/2,z1,h(s))]
        for i in range(4): L(a[i],a[(i+1)%4],(80,80,255))
cv2.imwrite(O+'ov07.jpg',np.vstack([c,d]),[1,90])
q=lambda u,v,out=0: (lambda r:(round(63.35-r[0],2),round(r[1]-ZF,2)))(onx(u,v,-117.36-out,p))
