# free.py OUT.jpg PRESET X,Y,Z,YAW,PITCH,FOV[,ROLL] [WxH]: our model from any camera
import sys,os,cv2
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, video_match as v
W,H=[int(q) for q in (sys.argv[4] if len(sys.argv)>4 else '1600x900').split('x')]; F.size(W,H); v.FOV,v.K1,v.K2=55.5,0,0
e=v.Engine('/tmp/free%d'%os.getpid(),tex=2048,frames=14)
for k,(o,c) in enumerate(zip(sys.argv[1].split('+'),sys.argv[3].split('+'))):
    c=[float(q) for q in c.split(',')]; c+=[0]*(7-len(c)); r=e.shot('s',c,sys.argv[2]); cv2.imwrite(o,r.rgb,[1,92])
e.close()
