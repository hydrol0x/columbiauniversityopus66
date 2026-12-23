import sys,json,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a3012a63aedbac5f7/tools')
import video_match as V
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/dodge/poses_dodge.json'))
def und(px):      # distorted pixel -> undistorted pixel
    f=V.focal(55.5); d=(np.array(px,float)-[V.W/2,V.H/2])/f; u=d.copy()
    for _ in range(12): r2=(u**2).sum(-1,keepdims=True); u=d/(1+V.K1*r2+V.K2*r2*r2)
    return u*f+[V.W/2,V.H/2]
def onplane(sec,px,axis,val,cam=None):
    c=cam or P[str(sec)]; q=und([px]); a=V.unproject(q,np.array([1.]),c)[0]; o=np.array(c[:3]); d=a-o; t=(val-o[axis])/d[axis]; return o+d*t
if __name__=='__main__':
    BAY=[-27.35,-23.05,-18.75,-14.45,-9.45,-4.72,0,4.72,9.45,14.45,18.75,23.05,27.35]; XM=31.38
    print('mine door',XM-18.75,'bays',[round(XM+b,2) for b in BAY])
    for n,px in dict(win1L=(20,130),win1R=(39,130),doorL=(109,175),doorR=(147,175),med=(127,126),p1=(71,187),p2L=(164,187),p3=(273,187),p4=(309,187)).items(): r=onplane(46,px,1,-88.85); print(46,n,round(r[0]+117.8,2),round(r[2],2))
    for n,px in dict(w4L=(331,145),w4R=(360,145),w5L=(424,150),w5R=(450,150),w6L=(507,150),w6R=(528,150),w7L=(574,150),p5=(381,187),p6=(409,187),p7=(470,187),p8=(495,187),p9=(545,187),p10=(565,187)).items(): r=onplane(46,px,1,-89.28); print(46,n,round(r[0]+117.8,2),round(r[2],2))
