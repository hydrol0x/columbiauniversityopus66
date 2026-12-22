import sys,json,numpy as np,cv2,types
sys.modules.setdefault('onnxruntime',types.ModuleType('onnxruntime'))
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f067ec539eee886'
sys.path.insert(0,W+'/tools'); import video_match as vm
P=json.load(open(W+'/poses_mine.json'))
def pic(s): return cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1))
def rect(img,cam,o,yaw,w,z0,z1,ppm,k=vm.K1):
    """wall plane (o, yaw, facade frame +x right) resampled to an orthographic picture"""
    h=int((z1-z0)*ppm);ww=int(w*ppm);x=(np.arange(ww)+.5)/ppm;z=z1-(np.arange(h)+.5)/ppm;X,Z=np.meshgrid(x,z);c,s=np.cos(yaw),np.sin(yaw)
    p=np.stack([o[0]+X*c,o[1]+X*s,Z],-1).reshape(-1,3); uv,zz=vm.project(p,cam,k); uv=uv.reshape(h,ww,2).astype(np.float32); m=(zz.reshape(h,ww)>0)
    r=cv2.remap(img,uv[...,0]-.5,uv[...,1]-.5,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_CONSTANT); r[~m]=0; return r
def grid(im,ppm,z1,step=5,x0=0):
    im=im.copy();h,w=im.shape[:2]
    for x in range(0,int(w/ppm)+1,step): cv2.line(im,(int(x*ppm),0),(int(x*ppm),h),(0,255,255),1); cv2.putText(im,str(x+x0),(int(x*ppm)+2,12),0,.45,(0,255,0),1)
    for z in range(int(np.ceil(z1-h/ppm)),int(z1)+1):
        if z%step==0: y=int((z1-z)*ppm); cv2.line(im,(0,y),(w,y),(0,255,255),1); cv2.putText(im,str(z),(2,y-2),0,.45,(0,255,0),1)
    return im
