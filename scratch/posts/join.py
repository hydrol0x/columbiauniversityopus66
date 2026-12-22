import sys,cv2,numpy as np
H=int(sys.argv[2]); ims=[]; W=1900
for f in sys.argv[3:]:
    im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/posts/'+f); k=H/im.shape[0]; im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); cv2.putText(im,f.replace('.png','').replace('sr_',''),(4,18),0,.55,(0,255,255),2); ims+=[im,np.zeros((H,4,3),np.uint8)]
rows=[[]]; w=0
for i in ims:
    if w+i.shape[1]>W and rows[-1]: rows.append([]); w=0
    rows[-1].append(i); w+=i.shape[1]
R=[np.hstack(r) for r in rows]; W=max(r.shape[1] for r in R); cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/posts/'+sys.argv[1],np.vstack([cv2.copyMakeBorder(r,0,4,0,W-r.shape[1],cv2.BORDER_CONSTANT) for r in R]),[1,93])
