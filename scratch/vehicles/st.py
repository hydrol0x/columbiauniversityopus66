import cv2,numpy as np,glob,sys
p=sys.argv[1]; w=1800; I=[cv2.imread(f) for f in sorted(glob.glob(f'/tmp/claude-0/s/948675706019/scratchpad/vehicles/f4/{p}*.jpg'))]; print([i.shape for i in I])
cv2.imwrite(sys.argv[2],np.vstack([cv2.resize(i,(w,int(i.shape[0]*w/i.shape[1])),interpolation=cv2.INTER_AREA) for i in I]),[1,88])
