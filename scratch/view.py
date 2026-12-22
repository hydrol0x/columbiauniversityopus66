# view.py OUT "sec x y yaw pitch" ... : solve each frame from that guess, save [undistorted frame | outlines on it | render]
import sys,os,pickle; os.environ['ELOFTR']='/tmp/claude-0/s/948675706019/scratchpad/match/eloftr_outdoor_opt.onnx'
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); from video_match import *
S='/tmp/claude-0/s/948675706019/scratchpad/'; out=sys.argv[1]; eng=Engine(S+'v_'+out,tex=512,frames=4); rows=[]; PF=S+'known.pkl'
for a in sys.argv[2:]:
    v=a.split(); sec=int(v[0]); K=pickle.load(open(PF,'rb')) if os.path.exists(PF) else {}; img=cv2.imread(S+'all/f_%04d.jpg'%(sec//2+1))
    if len(v)>1: r=solve(eng,img,[float(v[1]),float(v[2]),1.7,float(v[3]),float(v[4]) if len(v)>4 else 6,FOV],k=K1,rounds=3,name='v'); cam=r['cam']; print(sec,r['ok'],r['inl'],r['n'],'med %.1f'%r['res'],np.round(cam,2),'eye %.2f'%(cam[2]-r['view'].ground),flush=True); 
    else: cam=K[sec]; r={'ok':False}
    if r['ok']: K=pickle.load(open(PF,'rb')) if os.path.exists(PF) else {}; K[sec]=cam; pickle.dump(K,open(PF,'wb'))
    w=eng.shot('v%d'%sec,cam); u=undistort(img,FOV,K1); rows.append(np.hstack([u,overlay(u,w),w.rgb]))
cv2.imwrite(S+out+'.jpg',np.vstack(rows)); eng.close()
