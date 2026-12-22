import cv2,numpy as np,json,sys,itertools
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
S='/tmp/claude-0/s/948675706019/scratchpad/'; W,H=1920,1080; F0=H/2/np.tan(np.radians(55.5/2))
secs=[608,610,612,614,616,618,620,622,624,626,628,630,632]
P0={int(k):v for k,v in json.load(open(S+'refvid/tour.poses.json')).items()}
def basis(yaw,pitch,roll):
    a,b,r=np.radians([yaw,pitch,roll]); f=np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)]); u0=np.array([0,0,1.])*np.cos(r)+np.array([np.sin(a),-np.cos(a),0])*np.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); u=np.cross(s,f); return np.stack([s,-u,f])
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a8e033d8e82f5a256/tools'); import video_match as v      # camera conventions of the project's own solver
basis=v.basis
if __name__=='__main__':
    sift=cv2.SIFT_create(9000,contrastThreshold=.012); K={};D={}; import scipy; print('scipy',scipy.__version__,cv2.__version__,flush=True)
    for s in secs:
        g=cv2.cvtColor(cv2.resize(cv2.imread(S+f'teachers/r{s}.jpg'),(W,H),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY); k,d=sift.detectAndCompute(cv2.createCLAHE(2.,(8,5)).apply(g),None); K[s]=np.array([p.pt for p in k],np.float32); D[s]=d/np.linalg.norm(d,axis=1,keepdims=True); D[s]=np.sqrt(np.abs(d)/np.abs(d).sum(1,keepdims=True)).astype(np.float32)
    M={}; 
    for a,b in itertools.combinations(secs,2):
        if len(K[a])<50 or len(K[b])<50: continue
        m=cv2.FlannBasedMatcher(dict(algorithm=1,trees=6),dict(checks=96)).knnMatch(D[a],D[b],k=2); g=[(x.queryIdx,x.trainIdx) for x,y in m if x.distance<.78*y.distance]
        if len(g)<25: continue
        g=np.array(g); Fm,mk=cv2.findFundamentalMat(K[a][g[:,0]],K[b][g[:,1]],cv2.USAC_MAGSAC,1.5,.9999,20000)
        if mk is None: continue
        g=g[mk.ravel()>0]; print(a,b,len(g),flush=True); 
        if len(g)>=20: M[(a,b)]=g
    import pickle; pickle.dump((K,M),open(S+'teachers/match.pkl','wb'))
