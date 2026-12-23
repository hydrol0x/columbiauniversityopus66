import sys,cv2,importlib.util,os
import numpy as np
sys.modules.setdefault('onnxruntime',type(sys)('onnxruntime'))
R=os.environ.get('RP','/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad09eb5e50d2a1910')
sp=importlib.util.spec_from_file_location('vm',R+'/tools/video_match.py'); vm=importlib.util.module_from_spec(sp); sp.loader.exec_module(vm)
def pic(s): return cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/all/f_{int(s)//2+1:04d}.jpg')
def und(s): return vm.undistort(pic(s),vm.FOV,vm.K1)
if __name__=='__main__':
    # crop OUT sec u0 v0 u1 v1 scale (undistorted 640x360 coords), several
    o=sys.argv[1]; ims=[]
    for a in sys.argv[2:]:
        s,u0,v0,u1,v1,k=[float(x) for x in a.split()]; im=und(s)[int(v0):int(v1),int(u0):int(u1)]; im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4)
        b=cv2.GaussianBlur(im,(0,0),k*.6); im=cv2.addWeighted(im,1.6,b,-.6,0)
        st=20 if k<6 else 10
        for q in range(int(np.ceil(u0/st))*st,int(u1),st): cv2.putText(im,str(q),(int((q-u0)*k),10),0,.35,(0,255,255),1); cv2.line(im,(int((q-u0)*k),12),(int((q-u0)*k),18),(0,255,255),1)
        for q in range(int(np.ceil(v0/st))*st,int(v1),st): cv2.putText(im,str(q),(0,int((q-v0)*k)+4),0,.35,(0,255,255),1)
        cv2.putText(im,str(int(s)),(30,28),0,.6,(0,255,0),2); ims.append(im)
    w=max(i.shape[1] for i in ims); ims=[cv2.copyMakeBorder(i,0,4,0,w-i.shape[1],0) for i in ims]; cv2.imwrite(o,np.vstack(ims),[1,93])
