import cv2,numpy as np,json,math,sys
D='/tmp/claude-0/s/948675706019/scratchpad/barnard/'
C=json.load(open(D+'cams.json')); W,H=960,540
def dist(r,n):      # render -> what the camera's lens would show
    F=H/2/math.tan(math.radians(55.5)/2)*C[n][6]; f2=H/2/math.tan(math.radians({'2282':54.1,'2299':54.3,'2316':54.0}.get(n,54.1))/2)
    u,v=np.meshgrid(np.arange(W)+.5,np.arange(H)+.5); d=np.stack([(u-W/2)/F,(v-H/2)/F],-1); q=d.copy()
    for _ in range(12): r2=(q**2).sum(-1,keepdims=True); q=d/(1-.08*r2+.01*r2*r2)
    return cv2.remap(r,(q[...,0]*f2+W/2-.5).astype('f'),(q[...,1]*f2+H/2-.5).astype('f'),cv2.INTER_LINEAR)
if __name__=='__main__':
    R=[]
    for n in sys.argv[2:]:
        v=cv2.resize(cv2.imread(D+f'sr{n}.png'),(W,H),interpolation=cv2.INTER_AREA); r=dist(cv2.imread(D+f'r/a{n}.jpg'),n); o=(r*.8).astype('uint8'); e=cv2.Canny(cv2.cvtColor(v,6),60,140); o[e>0]=(0,255,255); R.append(np.hstack([v,o if sys.argv[1]!='c.jpg' else r]))
    cv2.imwrite(D+sys.argv[1],np.vstack(R))
