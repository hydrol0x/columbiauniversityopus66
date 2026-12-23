# rawc.py OUT FILM SEC U V W H [scale]  (no undistort)
import sys,cv2
o,f,s=sys.argv[1:4]; U,V,W,H=map(int,sys.argv[4:8]); t=float(sys.argv[8]) if len(sys.argv)>8 else 1
i=cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/refvid/{f}/f_{int(s)//2+1:04d}.jpg'); h,w=i.shape[:2]; x=min(max(0,U-W//2),max(0,w-W)); y=min(max(0,V-H//2),max(0,h-H)); i=i[y:y+H,x:x+W]
cv2.imwrite(o,cv2.resize(i,None,fx=t,fy=t,interpolation=cv2.INTER_CUBIC if t>1 else cv2.INTER_AREA),[1,93])
