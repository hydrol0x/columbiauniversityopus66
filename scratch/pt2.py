import sys,os,json; os.environ['ELOFTR']='/tmp/claude-0/s/948675706019/scratchpad/match/eloftr_outdoor_opt.onnx'
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); from video_match import *
import time,pickle
S='/tmp/claude-0/s/948675706019/scratchpad/'; part=int(sys.argv[1]); eng=Engine(S+'probe%d'%part)
G={0:(-141,-104.7,0),32:(-128,-104.7,0),64:(-85,-104.7,0),96:(-60,-100,-50),112:(-35,-104,0),144:(-4,-108,-95),176:(5,-120,100),192:(-28,-78,110),208:(-38,-72,60),224:(-22,-60,25),256:(0,-54,90),288:(33,-28,75),320:(30,8,85),336:(30,22,75),352:(38,40,140)}
out={}
for i,(sec,g) in enumerate(G.items()):
    if i%2!=part: continue
    img=cv2.imread(S+'all/f_%04d.jpg'%(sec//2+1)); t=time.time(); r=solve(eng,img,[g[0],g[1],1.7,g[2],6,66],k=-.06,free_fov=1,rounds=4,name='q%d'%sec); c=r['cam']; print(sec,r['ok'],r['inl'],r['n'],'med %.2f'%r['res'],np.round(c,2),'eye %.2f'%(c[2]-r['view'].ground),round(time.time()-t,1),flush=True)
    v=eng.shot('q%d'%sec,c); und=undistort(img,c[5],-.06); cv2.imwrite(S+'Q%03d.jpg'%sec,np.hstack([und,overlay(und,v),v.rgb])); r.pop('view'); out[sec]=r
pickle.dump(out,open(S+'poses%d.pkl'%part,'wb')); eng.close()
