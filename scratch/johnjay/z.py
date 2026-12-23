import cv2,sys,numpy as np
# z.py OUT sec x0 y0 x1 y1 scale [sec x0 y0 x1 y1 scale ...] stacked vertically
o=[];a=sys.argv[2:]
for k in range(0,len(a),6):
    s,x0,y0,x1,y1,sc=[float(v) for v in a[k:k+6]]
    i=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1))[int(y0):int(y1),int(x0):int(x1)]
    i=cv2.resize(i,None,fx=sc,fy=sc,interpolation=cv2.INTER_LANCZOS4); g=cv2.GaussianBlur(i,(0,0),sc*.6); i=np.clip(i*1.7-g*.7,0,255).astype(np.uint8)
    f=(i/255.)**.75*255; o.append(f.astype(np.uint8))
w=max(i.shape[1] for i in o); o=[cv2.copyMakeBorder(i,0,6,0,w-i.shape[1],cv2.BORDER_CONSTANT) for i in o]
cv2.imwrite(sys.argv[1],np.vstack(o))
