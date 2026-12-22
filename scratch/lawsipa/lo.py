# video_match: runs far. pairwise dense matches between neighbouring frames
import os,sys,json,math,pickle,numpy as np,cv2,multiprocessing as mp
S='/tmp/claude-0/s/948675706019/scratchpad/'; W=S+'lawsipa/'; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); os.environ.setdefault('ELOFTR',S+'match/eloftr_outdoor_opt.onnx'); os.environ['ELOFTR']=S+'match/eloftr_outdoor_opt.onnx'
import video_match as v
secs,tr=pickle.load(open(W+'tracks2.pkl','rb')); P=json.load(open(W+'tour.poses.json'))
def pic(s): v.W,v.H=640,360; v.K2=.01; return v.undistort(cv2.resize(cv2.imread(f'{S}refvid/tour/f_{s//2+1:04d}.jpg'),(640,360),interpolation=cv2.INTER_AREA),55.5,-.08)
def one(ab):
    a,b=ab; v.W,v.H=640,360
    try: p,q,c=v._match(pic(a),pic(b))
    except Exception as e: return a,b,np.zeros((0,2)),np.zeros((0,2)),np.zeros(0)
    return a,b,p*3,q*3,c
if __name__=='__main__':
    J=[]
    for i,a in enumerate(secs):
        for b in secs[i+1:i+7]:
            dy=abs((P[str(a)][3]-P[str(b)][3]+180)%360-180)
            if dy<45 and b-a<=14: J.append((a,b))
    with mp.Pool(8) as p: R=list(p.imap_unordered(one,J))
    for r in sorted(R,key=lambda r:r[:2]): print(r[0],r[1],len(r[2]),end='; ')
    pickle.dump(R,open(W+'lo.pkl','wb'))
