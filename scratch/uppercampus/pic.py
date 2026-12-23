# pic.py OUT SEC [x0 y0 x1 y1 scale] : lens-corrected frame (640x360 coords) with ruler ticks
import sys; sys.path.insert(0,'tools'); import video_match as V,cv2,numpy as np
SP='/tmp/claude-0/s/948675706019/scratchpad'
def one(s,box=None,sc=3):
    u=V.undistort(cv2.imread(f'{SP}/all/f_{int(s)//2+1:04d}.jpg'),V.FOV,V.K1); x0,y0,x1,y1=box or (0,0,640,360); c=u[y0:y1,x0:x1]; c=cv2.resize(c,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC); lab=cv2.cvtColor(c,cv2.COLOR_BGR2LAB); lab[...,0]=cv2.createCLAHE(1.5,(6,4)).apply(lab[...,0]); c=cv2.cvtColor(lab,cv2.COLOR_LAB2BGR)
    st=20 if sc>=3 else 40
    for x in range((x0//st+1)*st,x1,st): cv2.line(c,((x-x0)*sc,0),((x-x0)*sc,6 if x%100 else 14),(0,0,255),1); cv2.putText(c,str(x),((x-x0)*sc+2,12),0,.35,(0,0,255),1); 
    for y in range((y0//st+1)*st,y1,st): cv2.line(c,(0,(y-y0)*sc),(6,(y-y0)*sc),(0,0,255),1); cv2.putText(c,str(y),(8,(y-y0)*sc+4),0,.35,(0,0,255),1)
    if '-g' in sys.argv:
        for x in range((x0//50+1)*50,x1,50): cv2.line(c,((x-x0)*sc,0),((x-x0)*sc,c.shape[0]),(0,255,255),1)
        for y in range((y0//50+1)*50,y1,50): cv2.line(c,(0,(y-y0)*sc),(c.shape[1],(y-y0)*sc),(0,255,255),1)
    return c
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x!='-g']
    if len(a)>4: cv2.imwrite(a[0],one(a[1],tuple(map(int,a[2:6])),int(a[6]) if len(a)>6 else 3))
    else: cv2.imwrite(a[0],np.vstack([one(s) for s in a[1:]]))
