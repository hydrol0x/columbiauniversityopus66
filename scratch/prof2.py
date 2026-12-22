import sys,time; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); from video_match import *
S='/tmp/claude-0/s/948675706019/scratchpad/'; t=time.time(); e=Engine(S+'prof'); c=[-.5,-115,1.7,-90,6,55.5,0]
for i in range(4): e.shot('a',c); print(round(time.time()-t,2)); t=time.time(); c[1]+=.3
e.p.kill()
