import sys,os; os.environ['ELOFTR']='/tmp/claude-0/s/948675706019/scratchpad/match/eloftr_outdoor_opt.onnx'
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); from video_match import *
import time
S='/tmp/claude-0/s/948675706019/scratchpad/'; eng=Engine(S+'probe'); 
tests=[(144,[-20,-86,1.7,-75,5,70]),(256,[0,-60,1.7,90,8,70]),(368,[-28,35,1.7,175,8,70])]
for sec,cam in tests:
    img=cv2.imread(S+'all/f_%04d.jpg'%(sec//2+1)); t=time.time(); r=solve(eng,img,cam,free_fov=2,rounds=4,name='p%d'%sec,verbose=True); print(sec,r['ok'],r['inl'],r['n'],round(r['res'],2),np.round(r['cam'],2),round(time.time()-t,1)); c=r['cam']; v=eng.shot('p%d'%sec,c); und=undistort(img,c[5],r.get('k',0)); cv2.imwrite(S+'P%d.jpg'%sec,np.hstack([und,overlay(und,v),v.rgb]))
eng.close()
