import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/revson'); sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/tools')
import os,json,cv2,numpy as np
os.chdir('/tmp/claude-0/s/948675706019/scratchpad')
from crop import crop
from frame import ll2loc,FT
import gz
def plan(out,x0,y0,x1,y1,ppm,gam=1.,shells=True,spots=True,clahe=False,g0=10):
    im=crop(x0,y0,x1,y1,ppm).copy()
    if clahe:
        lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB); lab[...,0]=cv2.createCLAHE(4.,(6,6)).apply(lab[...,0]); im=cv2.cvtColor(lab,cv2.COLOR_LAB2BGR)
    if gam!=1: im=(255*(im/255.)**gam).astype(np.uint8)
    P=lambda x,y:(int((x-x0)*ppm),int((y1-y)*ppm))
    for g in range(int(x0//g0)*g0,int(x1)+1,g0): cv2.line(im,P(g,y0),P(g,y1),(255,255,255) if g%50==0 else (140,140,140),1); cv2.putText(im,str(g),(P(g,y1)[0]+2,12),0,.42,(0,255,0),1)
    for g in range(int(y0//g0)*g0,int(y1)+1,g0): cv2.line(im,P(x0,g),P(x1,g),(255,255,255) if g%50==0 else (140,140,140),1); cv2.putText(im,str(g),(2,P(x0,g)[1]-2),0,.42,(0,255,0),1)
    if shells:
        for b in gz.blds():
            A=np.concatenate([s for t,s in b['surf']]); lo=A.min(0); hi=A.max(0)
            if hi[0]<x0 or lo[0]>x1 or hi[1]<y0 or lo[1]>y1: continue
            for t,s in b['surf']:
                if t=='R':
                    q=np.array([P(*v[:2]) for v in s]); cv2.polylines(im,[q],True,(0,0,255),1); c=q.mean(0).astype(int)
                    A2=cv2.contourArea(q.astype(np.float32))/ppm**2
                    if A2>8: cv2.putText(im,'%.1f'%s[:,2].mean(),tuple(int(v) for v in c-[12,0]),0,.38,(0,255,255),1)
    if spots:
        for f in json.load(open('raw/elevation.geojson'))['features']:
            x,y=ll2loc(*f['geometry']['coordinates'][:2]); p=f['properties']
            if x0<x<x1 and y0<y<y1: cv2.circle(im,P(x,y),3,(255,0,255),-1); cv2.putText(im,'%.1f/%s'%(float(p['elevation'])*FT,p['feat_code'][-2:]),(P(x,y)[0]+4,P(x,y)[1]+4),0,.4,(255,120,255),1)
    cv2.imwrite('revson/'+os.path.basename(out),im)
if __name__=='__main__':
    a=sys.argv; plan(a[1],*map(float,a[2:7]),gam=float(a[7]) if len(a)>7 else 1.,clahe=len(a)>8)
