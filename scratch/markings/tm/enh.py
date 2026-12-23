"""enh.py OUT PPM "x0 y0 x1 y1" ...: aerial with the shadows evened out"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/markings')
import strips as T, numpy as np, cv2, crop as C
def enh(x0,y0,x1,y1,ppm):
    I=C.crop(x0,y0,x1,y1,ppm).astype(np.float32)+2; L=np.log(I); m=L.mean(2,keepdims=True); B=cv2.GaussianBlur(L.mean(2),(0,0),ppm*1.6)[...,None]; E=np.exp((L-m)*1.3+(m-B)*1.1)*110
    return T.tick(np.clip(E,0,255).astype(np.uint8),x0,y0,x1,y1,ppm,5,5)
P=[enh(*map(float,b.split()),float(sys.argv[2])) for b in sys.argv[3:]]; h=max(p.shape[0] for p in P); cv2.imwrite(sys.argv[1],np.hstack([cv2.copyMakeBorder(p,0,h-p.shape[0],0,4,0) for p in P]),[1,92])
