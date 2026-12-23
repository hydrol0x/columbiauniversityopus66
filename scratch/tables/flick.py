# two frames a pixel apart: how much of the picture changes that a shift by one pixel does not explain (morningside, video_match)
import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F,cv2,numpy as np,math
v=F.v; W,H=1920,1080; F.size(W,H); e=v.Engine('/tmp/tbf%d'%os.getpid(),tex=2048,frames=16); D='/tmp/claude-0/s/948675706019/scratchpad/tables/'
for n,c in [(k,x) for k,x in dict(strap=(36.9,186.6,47.95,-110,-8,50,0),revson=(128,-44,50.05,110,-8,50,0),south=(140.8,-55.6,50,-110,-4,50,0),greene=(153.2,-60,50,100,-6,50,0),quad=(85.6,-150,41.4,-88,-6,50,0)).items() if len(sys.argv)<2 or k in sys.argv[1:]]:
    px=math.degrees(2*math.atan(math.tan(math.radians(c[5])/2)/H)); im=[]
    for k in (0,.5,1): d=list(c); d[3]-=k*px; im.append(e.shot('%s%d'%(n,k*2),d,'overcast').rgb.astype(np.float32))
    a,b,g=im; s=np.roll(g,1,1); df=np.abs(s-a).max(2); dh=np.abs(.5*(a+s)-np.roll(b,0,1)).max(2); lo=H//3
    print(n,'mean %.2f  >20: %.3f%%  >50: %.4f%%'%(df[lo:,2:-2].mean(),100*(df[lo:,2:-2]>20).mean(),100*(df[lo:,2:-2]>50).mean()),flush=True)
    cv2.imwrite(D+'fl_%s.jpg'%n,np.vstack([a[lo:],np.repeat(np.clip(df[lo:]*4,0,255)[...,None],3,2)]),[1,90])
e.close()
