import sys,os,cv2,numpy as np
sys.path.insert(0,'tools'); import importlib; vm=importlib.import_module('video_match')
def u(sec): return vm.undistort(cv2.imread(f"{os.environ['FRAMES']}/f_{int(sec)//2+1:04d}.jpg"),vm.FOV,vm.K1)
if __name__=='__main__':
    out=sys.argv[1]
    for s in sys.argv[2:]:
        i=cv2.resize(u(s),None,fx=2.5,fy=2.5,interpolation=cv2.INTER_CUBIC)
        for k in range(0,640,40): cv2.line(i,(int(k*2.5),0),(int(k*2.5),6 if k%80 else 14),(0,0,255),1); cv2.putText(i,str(k),(int(k*2.5)+2,12),0,.38,(0,0,255),1)
        for k in range(0,360,20): cv2.line(i,(0,int(k*2.5)),(14,int(k*2.5)),(0,0,255),1); cv2.putText(i,str(k),(16,int(k*2.5)+4),0,.38,(0,0,255),1)
        cv2.imwrite(f"{out}_{s}.jpg",i)
