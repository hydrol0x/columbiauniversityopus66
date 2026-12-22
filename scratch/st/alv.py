# undistorted 4K crops round Alma Mater with a pixel grid, and the drawn corners of the pedestal as the solved camera puts them (looks at the film like video_match.py)
import sys,json,numpy as np,cv2,os
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.argv=['x']; sys.path.insert(0,S); os.chdir('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0'); import film as F
v=F.v; O=np.array([-.15,-52.645,45.249]); 
M=json.load(open('poses_mine.json'))
def cam(f,s):
    k=f+s; q=S+'st/apose.json'; X=json.load(open(q)) if os.path.exists(q) else {}
    return X[k] if k in X else M[s] if f=='tour' and s in('240','256') else F.cam(f,s)
def img(f,s): F.lens(f); return F.film(f,s)
def proj(P,f,s): F.lens(f); F.size(3840,2160); return v.project(np.atleast_2d(P)+O,cam(f,s))[0]
SZ=.664; ZP=(.105+.474+1.24+.68)*SZ
def corners():
    o=[]
    for hx,hy,z0,z1 in ((1.37,1.20,-.579,-.105),(1.477,1.40,-1.819,-.579),(1.31,1.15,-.105,0)):
        for z in (z0,z1): c=[(a*hx*SZ,b*hy*SZ,ZP+z*SZ) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]; o.append(c)
    return o
if __name__=='__main__':
    for f,s,(x0,y0,x1,y1) in (('tour','234',(2350,650,3450,1750)),('tour','266',(1750,700,2650,1750)),('kid','206',(1300,100,2900,1700)),('feb21','248',(1150,600,2650,2160)),('tour','256',(1250,0,2350,1500))):
        m=img(f,s).copy(); m=np.clip((m/255.)**.62*255,0,255).astype(np.uint8)
        for c in corners(): cv2.polylines(m,[np.round(proj(c,f,s)).astype(np.int32)],True,(0,0,255),1)
        c=m[y0:y1,x0:x1]; k=1300/(y1-y0); c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
        for g in range((x0//100+1)*100,x1,100): X=int((g-x0)*k); cv2.line(c,(X,0),(X,8),(0,255,255),2); cv2.putText(c,str(g),(X-18,22),0,.4,(0,255,255),1)
        for g in range((y0//100+1)*100,y1,100): Y=int((g-y0)*k); cv2.line(c,(0,Y),(8,Y),(0,255,255),2); cv2.putText(c,str(g),(10,Y+4),0,.4,(0,255,255),1)
        cv2.imwrite(S+'st/v_%s%s.jpg'%(f,s),c,[1,92]); print(f,s,c.shape,cam(f,s))
