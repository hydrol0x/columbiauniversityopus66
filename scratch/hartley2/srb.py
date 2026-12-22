# srb.py "T:DT:SEC" ... : sharper stills (undistorted afterwards) into sr/SEC.png ; T in film time
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hamilton'); sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
import sr,cv2,numpy as np,video_match as vm
def undist(img,k):
    h,w=img.shape[:2]; f=vm.focal(vm.FOV); y,x=np.mgrid[0:h,0:w].astype(np.float32); p=np.stack([((x+.5)/k-320)/f,((y+.5)/k-180)/f],-1); q=vm.distort(p,vm.K1)*f; return cv2.remap(img,((q[...,0]+320)*k-.5).astype(np.float32),((q[...,1]+180)*k-.5).astype(np.float32),cv2.INTER_CUBIC)
for a in sys.argv[1:]:
    t,dt,n=a.split(':')[:3]; im=sr.sr(float(t),float(dt),f'sr/raw_{n}.jpg',3); cv2.imwrite(f'sr/{n}.png',undist(im,3))
