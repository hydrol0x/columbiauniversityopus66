import sys,os,math; os.environ['ELOFTR']='/tmp/claude-0/s/948675706019/scratchpad/match/eloftr_outdoor_opt.onnx'
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); from video_match import *
from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Ro
S='/tmp/claude-0/s/948675706019/scratchpad/'
pairs=[(98,102),(104,108),(126,130),(130,134),(134,138),(138,142),(156,160),(160,164),(990,994),(1050,1054),(1132,1136),(1272,1276),(1280,1284),(1288,1292),(1328,1332),(1336,1340),(1776,1780),(2110,2114),(2256,2260),(864,868),(604,608),(612,616)]
I=lambda s:cv2.imread(S+'all/f_%04d.jpg'%(s//2+1)); M=[]
import time; t=time.time()
for a,b in pairs:
    p,q,c=match(I(a),I(b)); g=c>.5; p,q=p[g],q[g]
    if len(p)<80: print(a,b,len(p),'few'); continue
    F,m=cv2.findFundamentalMat(p,q,cv2.FM_RANSAC,2.,.999,3000); m=m.ravel()>0; p,q=p[m],q[m]; sh=np.median(q-p,axis=0); print(a,b,len(p),'shift',np.round(sh)); 
    if len(p)>60: i=np.random.RandomState(0).permutation(len(p))[:300]; M.append((a,b,p[i],q[i]))
print('matched',round(time.time()-t))
def und(uv,L):
    f,k1,k2,asp=L; x=(uv-[W/2,H/2])/[f*asp,f]; u=x.copy()
    for _ in range(12): r2=(u**2).sum(1,keepdims=True); u=x/(1+k1*r2+k2*r2*r2)
    return np.concatenate([u,np.ones((len(u),1))],1)
def res(v,mask,L0,full=False):
    L=np.array(L0,float); L[np.array(mask,bool)]=(v[:sum(mask)]*np.array([300,.1,.1,.02])[np.array(mask,bool)]); o=[]; n0=sum(mask)
    for i,(a,b,p,q) in enumerate(M):
        w=v[n0+5*i:n0+5*i+5]; Rm=Ro.from_rotvec(w[:3]).as_matrix(); th,ph=w[3:]; t=np.array([math.cos(ph)*math.cos(th),math.sin(ph),math.cos(ph)*math.sin(th)]); E=np.cross(np.eye(3),t)@Rm if 0 else np.array([[0,-t[2],t[1]],[t[2],0,-t[0]],[-t[1],t[0],0]])@Rm
        x=und(p,L); y=und(q,L); Ex=x@E.T; Ey=y@E; d=(y*Ex).sum(1)/np.sqrt(Ex[:,0]**2+Ex[:,1]**2+Ey[:,0]**2+Ey[:,1]**2)*L[0]; o.append(d if full else d/math.sqrt(len(d))*10)
    return o if full else np.concatenate(o)
def go(mask,L0):
    best=None; v0=[]
    for (a,b,p,q) in M:
        x=und(p,L0); y=und(q,L0); K=np.eye(3); E,m=cv2.findEssentialMat(x[:,:2],y[:,:2],K,method=cv2.RANSAC,prob=.999,threshold=1.5/L0[0]); _,Rm,t,_=cv2.recoverPose(E[:3],x[:,:2],y[:,:2],K); t=t.ravel(); v0+=[*Ro.from_matrix(Rm).as_rotvec(),math.atan2(t[2],t[0]),math.asin(np.clip(t[1],-1,1))]
    v=np.concatenate([np.array(L0)[np.array(mask,bool)]/np.array([300,.1,.1,.02])[np.array(mask,bool)],v0]); r=least_squares(res,v,args=(mask,L0),loss='soft_l1',f_scale=.5,max_nfev=60); L=np.array(L0,float); L[np.array(mask,bool)]=r.x[:sum(mask)]*np.array([300,.1,.1,.02])[np.array(mask,bool)]; return r,L
for f0 in (240,300,360):
    for mask in ([1,1,0,0],[1,1,1,0]):
        r,L=go(mask,[f0,-.05,0,1]); full=res(r.x,mask,[f0,-.05,0,1],True); print(f0,mask,'cost %.2f f %.1f (vfov %.1f) k1 %.4f k2 %.4f asp %.4f'%(r.cost,L[0],2*math.degrees(math.atan(180/L[0])),*L[1:]),'med',np.round([np.median(np.abs(x)) for x in full],2),flush=True)
