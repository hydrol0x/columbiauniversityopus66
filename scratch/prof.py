import sys,os,time; os.environ['ELOFTR']='/tmp/claude-0/s/948675706019/scratchpad/match/eloftr_outdoor_opt.onnx'
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); from video_match import *
S='/tmp/claude-0/s/948675706019/scratchpad/'; a=cv2.imread(S+'all/f_0073.jpg'); b=cv2.imread(S+'all/f_0074.jpg')
for i in range(3): t=time.time(); p,q,c=match(a,b); print('match',round(time.time()-t,2),len(p))
