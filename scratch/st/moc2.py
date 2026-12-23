import sys,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path[:0]=['/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools']
import video_match as v
P=json.load(open(S+'refvid/tour.poses.json')); v.W,v.H=640,360; T=np.array([141.4,-18.5,50.0]); o=[]
def crop(n,side=700,m=3.6):
    c=P[n]; d=T-np.array(c[:3]); B=v.basis(c[3],c[4],c[6]); q=B@d; f=v.focal(c[5]); p=v.distort((q[:2]/q[2])[None],v.K1)[0]*f+[320,180]; r=m/2/np.linalg.norm(d)*f*6
    im=cv2.imread(S+'refvid/tour/f_%04d.jpg'%(int(n)//2+1)); M=np.array([[side/(2*r),0,side/2-p[0]*6*side/(2*r)],[0,side/(2*r),side/2-p[1]*6*side/(2*r)]]); t=cv2.warpAffine(im,M,(side,side),flags=cv2.INTER_CUBIC if r<side/2 else cv2.INTER_AREA)
    return np.clip((t/255.)**.7*285,0,255).astype(np.uint8),np.degrees(np.arctan2(d[1],d[0])),np.linalg.norm(d)
if __name__=='__main__':
    for n in sys.argv[1:]:
        t,az,L=crop(n)
        for g in range(0,700,50): c=(0,255,255) if g%100==0 else (120,160,160); cv2.line(t,(g,0),(g,8 if g%100 else 16),c,1); cv2.line(t,(0,g),(8 if g%100 else 16,g),c,1); (g%100==0) and (cv2.putText(t,str(g),(g+2,26),0,.4,c,1),cv2.putText(t,str(g),(18,g+4),0,.4,c,1))
        cv2.putText(t,'%s az%.1f %.1fm'%(n,az,L),(420,690),0,.6,(0,0,255),2); o.append(t)
    cv2.imwrite('mo.jpg',np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)]),[1,88])
