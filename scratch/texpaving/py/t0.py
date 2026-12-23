import sys,time; sys.path.insert(0,sys.path[0]); from lab import *
t=time.time(); L=Lab(size=1024); print('setup',time.time()-t); print(L.sh[0],L.px.max(),L.px.mean((0,1)))
Q=[('M_HERRINGBONE',-2,-30,2,60),('M_CONCRETE',-2.6,-30,-2,60),('M_CONCRETE',2,-30,2.6,60)]
t=time.time(); a=L.shot((0,0,1.6,90,-9,55.5),Q,640,360,4); print('shot',time.time()-t); b=L.shot((0,0,1.6,90,-35,45),Q,960,540,4); cv2.imwrite('lab0.jpg',a); cv2.imwrite('lab1.jpg',b)
