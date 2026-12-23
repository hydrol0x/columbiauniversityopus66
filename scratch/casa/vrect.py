import sys, os, json, numpy as np, cv2
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad1018e41f4bad21f'; sys.path.insert(0,R+'/tools')
import video_match as vm
A='/tmp/claude-0/s/948675706019/scratchpad/all/'; pose=json.load(open(R+'/poses_mine.json'))
def img(s): return cv2.imread(A+f'f_{int(s)//2+1:04d}.jpg')
def face(s,fc,a0,a1,z0,z1,ppm,plane,gain=1.4,grid=True,step=1):
    cam=pose[str(s)]; im=img(s); w=int((a1-a0)*ppm); h=int((z1-z0)*ppm); u=np.linspace(a0,a1,w,endpoint=False); v=np.linspace(z1,z0,h,endpoint=False); U,Z=np.meshgrid(u,v)
    if fc=='S': P=np.stack([149.15+U.ravel(),np.full(U.size,plane),Z.ravel()],1)
    if fc=='W': P=np.stack([np.full(U.size,plane),19.75-U.ravel(),Z.ravel()],1)
    if fc=='E': P=np.stack([np.full(U.size,plane),-10.4+U.ravel(),Z.ravel()],1)
    uv,zc=vm.project(P,cam,vm.K1); uv=uv.reshape(h,w,2).astype(np.float32); o=cv2.remap(im,uv[...,0]-.5,uv[...,1]-.5,cv2.INTER_CUBIC,borderValue=0); o[(zc<.1).reshape(h,w)]=0; o=np.clip(o*gain,0,255).astype(np.uint8)
    if grid:
        for t in np.arange(np.ceil(a0/step)*step,a1,step): X=int((t-a0)*ppm); cv2.line(o,(X,0),(X,h),(0,0,255) if round(t)%5==0 else (0,140,255),1); cv2.putText(o,f'{t:g}',(X+2,11),0,.4,(0,0,255),1)
        for t in np.arange(np.ceil(z0/step)*step,z1,step): Y=int((z1-t)*ppm); cv2.line(o,(0,Y),(w,Y),(255,160,0),1); cv2.putText(o,f'{t:g}',(2,Y-2),0,.4,(255,90,0),1)
    return o
if __name__=='__main__':
    a=face(1134,'S',-.5,12.7,47,62.5,45,-10.4); b=face(1136,'S',-.5,12.7,47,62.5,45,-10.4); c=face(1148,'S',-.5,12.7,47,62.5,45,-10.4); cv2.imwrite('south.jpg',np.concatenate([a,b,c],1))
    a=face(960,'W',-1,31,44,72,24,149.15,1.2); b=0; cv2.imwrite('west2.jpg',a)
