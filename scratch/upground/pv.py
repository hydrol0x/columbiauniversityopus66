# pv.py OUT dir... : pairs side by side (film | ours), 950 wide each
import cv2,numpy as np,glob,sys
o=[]
for d in sys.argv[2:]:
    for f in sorted(glob.glob(d+'/*.jpg')):
        i=cv2.imread(f); h=i.shape[0]//2; r=[cv2.resize(p,(960,540),interpolation=cv2.INTER_AREA) for p in (i[:h],i[h:])]; o.append(np.hstack(r))
cv2.imwrite(sys.argv[1],np.vstack(o),[1,88])
