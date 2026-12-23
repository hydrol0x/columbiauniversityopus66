import cv2,numpy as np,sys
# pp.py OUT K SEC:x0,y0,x1,y1 ... stacks footage over render
O=[]; k=float(sys.argv[2]); W='/tmp/claude-0/s/948675706019/scratchpad/stpauls/work/'
for a in sys.argv[3:]:
    s,_,c=a.partition(':'); x0,y0,x1,y1=[float(q) for q in c.split(',')] if c else (0,0,640,360)
    f,r=[cv2.imread(f'{W}{q}_{s}.png') for q in 'fr']; z=f.shape[1]/640; f,r=[cv2.resize(i[int(y0*z):int(y1*z),int(x0*z):int(x1*z)],None,fx=k*1.5/z,fy=k*1.5/z,interpolation=3) for i in (f,r)]; hor=(x1-x0)<(y1-y0)*1.2; g=np.zeros((f.shape[0],8,3) if hor else (8,f.shape[1],3),np.uint8); O.append((np.hstack if hor else np.vstack)([f,g,r]))
m=max(o.shape[1] for o in O); cv2.imwrite(sys.argv[1],np.vstack([cv2.copyMakeBorder(o,0,10,0,m-o.shape[1],0) for o in O]))
