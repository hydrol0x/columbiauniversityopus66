import cv2,numpy as np,os,sys
S='/tmp/claude-0/s/948675706019/scratchpad/'; F=os.environ.get('FULL',S+'full/')
Q=[(38,(515,60,560,260),(512,110,545,280)),(38,(135,60,158,230),(142,90,165,270)),(46,(198,130,248,270),(195,130,245,270)),(1520,(505,20,575,340),(460,60,530,330)),(2120,(110,150,165,340),(560-0,0,1,1)),(2154,(580,100,625,330),(588,60,632,320)),(2164,(295,40,370,340),(450,110,500,310))]
# neutral reference in each frame: limestone / granite wall region in both
for s,a,b in Q:
    i=cv2.imread(F+f'{s:04d}.png'); f,o=i[:,:640],i[:,640:]; m=lambda x,r:np.median(x[r[1]:r[3],r[0]:r[2]].reshape(-1,3),0)[::-1].round()
    sd=lambda x,r:(lambda L:np.std(L-cv2.GaussianBlur(L,(0,0),8)))(np.log(cv2.cvtColor(x[r[1]:r[3],r[0]:r[2]],6).astype(np.float32)+3))
    if b[2]>b[0]: print(s,'film',m(f,a),'%.3f'%sd(f,a),'ours',m(o,b),'%.3f'%sd(o,b))
