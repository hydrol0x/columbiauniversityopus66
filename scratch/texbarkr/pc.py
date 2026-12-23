import cv2,numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/'
f=lambda s: cv2.imread(S+'refvid/tour/f_%04d.jpg'%(s//2+1))
def st(n,p,down=1):
    if down!=1: p=cv2.resize(p,None,fx=down,fy=down,interpolation=cv2.INTER_AREA)
    l=((p/255.)**2.2); m=l.reshape(-1,3).mean(0)[::-1]; y=l@[.07,.72,.21]; q=np.percentile(y,[5,20,35,50,65,80,95])/y.mean(); hp=y-cv2.GaussianBlur(y,(0,0),3); print(f'{n:14s} rgb {np.round(m/m[0],2)}  pct {q.round(2)}  fine {hp.std()/y.mean():.2f}')
st('film 348 near',f(348)[1640:1880,2950:3840]); st('film 348 mid',f(348)[1330:1560,1830:2400]); st('film 362',f(362)[1960:2160,2300:3000])
b=cv2.imread(sys.argv[1]); st('ours near',b[560:800,100:1300]); st('ours mid',b[330:520,100:1300])
