import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/lewisohn'); os.chdir('/tmp/claude-0/s/948675706019/scratchpad/lewisohn')
import numpy as np; from ph import onx
p=np.load('ph.npy')
def q(X,Y,x): r=onx(1400+X*1.1555/1.75,1330+Y*1.1555/1.75,x,p); return round(r[0],2),round(r[1],2)
for x in (-117,-115.5,-114): print(x,'dormer eave L/R',q(820,130,x),q(985,125,x),'wall L/R bottom',q(862,170,x),q(978,172,x),'rail',q(830,178,x),q(1030,180,x),'left wall',q(830,125,x))
print('apex',q(888,88,-111),q(870,90,-112),'ridge',q(410,55,-108.8),q(1240,108,-108.8),'eave/roof start')
for x in (-109.6,-108.8): print('ventN',q(475,60,x),q(562,63,x),q(472,30,x),q(565,30,x),q(500,20,x),'ventS',q(1102,100,x),q(1187,103,x),q(1100,72,x),q(1190,72,x),q(1130,64,x))
