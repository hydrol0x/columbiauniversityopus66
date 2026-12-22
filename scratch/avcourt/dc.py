# dc.py OUT FILM FRAME x y w h [k]
import cv2,sys; S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'; W='/tmp/claude-0/s/948675706019/scratchpad/avcourt/c/'
o,f,n,x,y,w,h=sys.argv[1:8]; k=float(sys.argv[8]) if len(sys.argv)>8 else 1; x,y,w,h=map(int,(x,y,w,h)); i=cv2.imread(f'{S}{f}/f_{int(n):04d}.jpg')[y:y+h,x:x+w]; cv2.imwrite(W+o,cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC),[1,92])
