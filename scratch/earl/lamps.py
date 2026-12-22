from ph3 import *
p=np.load('ph3.npy'); c=Cam(p)
for yc in (-4.33,): 
    for u,v in ((3164,2632),(3121,2632),(3207,2632),(3164,2346)): print(c.on(1,yc,u,v))
