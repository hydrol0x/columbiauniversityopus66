import sys,os,numpy as np,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F
v=F.v; F.lens('tour'); F.size(1920,1080); e=v.Engine('/tmp/shim%d'%os.getpid(),tex=2048,frames=14)
for n,c in (('low',[-.5,-118.,43.3,90.,2.5,55.5,0]),('mid',[-20.,-84.,45.0,62.,1.,55.5,0])):
    a=e.shot('a',c,'overcast').rgb; d=list(c); d[0]+=.004; b=e.shot('b',d,'overcast').rgb; x=np.abs(a.astype(float)-b).mean(2); cv2.imwrite(S+f'steps4k/shim_{n}.jpg',np.vstack([a,np.clip(cv2.applyColorMap(np.uint8(np.clip(x*12,0,255)),cv2.COLORMAP_INFERNO),0,255)]))
    print(n,a.shape,[round(x[y:y+90].mean(),2) for y in range(0,1080,90)])
e.close()
