"""shots.py OUT.jpg spec... : one engine session. spec: a second (film | outlines | render) or name=x,y,z,yaw,pitch,fov (render only)"""
import sys,json,cv2,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools')
import video_match as v
P=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/poses_mine.json')); D='/tmp/claude-0/s/948675706019/scratchpad/statues/'
cap=cv2.VideoCapture('/mnt/user-data/uploads/628b29af-b16c-4952-9b55-f7d5546a920e/columbiatour.mp4')
def film(s): cap.set(cv2.CAP_PROP_POS_FRAMES,int((s+1)*29.97)); return cap.read()[1]
if __name__=='__main__':
    eng=v.Engine(D+'shots_w'); A=[]; B=[]
    for q in sys.argv[2:]:
        if '=' in q: n,c=q.split('='); w=eng.shot('s',[float(a) for a in c.split(',')]+[0.],'overcast'); im=w.rgb.copy(); cv2.putText(im,n,(8,20),0,.6,(0,0,255),2); B.append(im)
        else: s=int(q); cam=P[q]; w=eng.shot('s',cam,v.light(s)); u=v.undistort(film(s),cam[5],v.K1); cv2.putText(u,q,(8,20),0,.6,(0,0,255),2); A.append(np.hstack([u,v.overlay(u,w),w.rgb])); np.savez_compressed(D+'w_%s.npz'%q,rgb=w.rgb,z=w.z,film=u,id=w.id)
    eng.close()
    while len(B)%3: B.append(B[0]*0)
    R=A+[np.hstack(B[i:i+3]) for i in range(0,len(B),3)]; cv2.imwrite(sys.argv[1],np.vstack(R))
