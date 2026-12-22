import sys; sys.argv=['x',"/tmp/claude-0/s/948675706019/scratchpad/texgranite/src","/tmp/claude-0/s/948675706019/scratchpad/texgranite/out","none"]
import importlib.util; sp=importlib.util.spec_from_file_location('cw','/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f7f89f7e59fa8ec/tools/cook_walls.py'); cw=importlib.util.module_from_spec(sp); sp.loader.exec_module(cw)
cw.SCAN='/tmp/claude-0/s/948675706019/scratchpad/texgranite/src'
import numpy as np,cv2
n='th_castle_wall_slates'; use=(2,3,5,6,8,9,14,17,18,19,20,22,26,27); F=cw.faces(n); c=cw.rd(n,'basecolor',4096); H=cw.integrate(cw.rd(n,'normal',4096),700); k=8; R=[]
for t in use:
    x,y,w,h=[q*k for q in F[t]]; a=c[y:y+h,x:x+w]; z=H[y:y+h,x:x+w]; z=np.clip((z-np.median(z))/40+.5,0,1); g=np.log(np.maximum(a,.02)).mean(-1); m=np.median(g,0); m=cv2.blur(m[None].astype(np.float32),(9,1))[0]; d=np.abs(m[24:]-m[:-24]); j=int(d.argmax()); print(t,w,h,'max upright step %.2f at %.2f'%(d.max(),j/w))
    s=170/h; q=np.vstack([cv2.resize(np.float32(a),(int(w*s),170)),np.repeat(cv2.resize(np.float32(z),(int(w*s),170))[...,None],3,2)]); q=np.pad(q,((0,0),(0,8),(0,0)))[:,:460]; q=cv2.copyMakeBorder(q,0,0,0,460-q.shape[1],cv2.BORDER_CONSTANT); q=np.ascontiguousarray((q*255).clip(0,255).astype(np.uint8)); cv2.putText(q,str(t),(5,25),0,.8,(255,255,0),2); R.append(q)
R+=[R[0]*0]*((-len(R))%4); cv2.imwrite('v1.jpg',(np.vstack([np.hstack(R[i:i+4]) for i in range(0,len(R),4)]))[...,::-1])
