"""simjob.py CLIP N1,N2,... [init.json]: similarity between a clip's structure from motion and the model, from matches of film frames with renders of the model"""
import sys,os,json,math,numpy as np,cv2,time
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools')
import video_match as v, pycolmap
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
S='/tmp/claude-0/s/948675706019/scratchpad/statues/'
def cams(d):
    rec=pycolmap.Reconstruction(d); C={}
    for i,im in rec.images.items(): T=im.cam_from_world().matrix(); R=T[:,:3]; C[int(im.name[1:7])]=(R,-R.T@T[:,3])
    return C
def topose(R,c):      # world->cam rotation (x right, y down, z forward) to x y z yaw pitch fov roll
    fw=R[2]; yaw=math.degrees(math.atan2(fw[1],fw[0])); pit=math.degrees(math.asin(np.clip(fw[2],-1,1))); b0=v.basis(yaw,pit,0); best=None
    a=math.degrees(math.atan2(np.dot(R[0],b0[1]),np.dot(R[0],b0[0])))
    for r in (a,-a):
        e=np.abs(v.basis(yaw,pit,r)-R).max()
        if best is None or e<best[0]: best=(e,r)
    return np.array([*c,yaw,pit,v.FOV,best[1]])
def fitsim(D,C,p,k=v.K1):
    """D: list of (n, P world Nx3, uv Nx2); p: log scale, rotvec, t, with R0"""
    R0=p['R']; x0=np.r_[math.log(p['s']),0,0,0,p['t']]; f=v.focal(v.FOV)
    def res(x):
        s=math.exp(x[0]); R=Ro.from_rotvec(x[1:4]).as_matrix()@R0; r=[]
        for n,P,uv in D:
            Rc,cc=C[n]; q=((P-x[4:7])/s@R-cc)@Rc.T; z=np.maximum(q[:,2:],.05); r.append((v.distort(q[:,:2]/z,k)*f+[320,180]-uv).ravel()/math.sqrt(len(P))*10)
        return np.concatenate(r)
    q=least_squares(res,x0,loss='cauchy',f_scale=1.5,x_scale=[.1,.05,.05,.05,1,1,1]); s=math.exp(q.x[0]); return dict(s=s,R=Ro.from_rotvec(q.x[1:4]).as_matrix()@R0,t=q.x[4:7])
def world(p,Rc,cc): return Rc@p['R'].T,p['s']*p['R']@cc+p['t']
def run(clip,ns,p,rounds=3,out=None,preset='overcast'):
    C=cams(S+clip+'_sfm/0'); eng=v.Engine(S+'vmj_'+clip); img={n:cv2.imread(S+clip+'/n%06d.png'%n) for n in ns}; f=v.focal(v.FOV)
    for it in range(rounds):
        D=[]
        for n in ns:
            R,c=world(p,*C[n]); w=eng.shot('s',topose(R,c),preset); a,b,cf=v.match(w.rgb,img[n])
            if len(a)<20: print(n,'few'); continue
            xi,yi=np.clip(a.astype(int),0,[639,359]).T; z=w.z[yi,xi]; g=(z>.5)&(z<400); P=v.unproject(a[g],z[g],w.cam_deg if hasattr(w,'cam_deg') else topose(R,c)); D.append((n,P,b[g]))
        p=fitsim(D,C,p); rr=[]
        for n,P,uv in D:
            Rc,cc=C[n]; q=((P-p['t'])/p['s']@p['R']-cc)@Rc.T; e=np.linalg.norm(v.distort(q[:,:2]/np.maximum(q[:,2:],.05),v.K1)*f+[320,180]-uv,axis=1); rr.append(f'{n}:{(e<4).sum()}/{len(e)}')
        print(clip,'round',it,'scale %.4f'%p['s'],np.round(p['t'],2),' '.join(rr),flush=True)
        np.savez(S+clip+'_sim.npz',**p)
    rows=[]; P={}
    for n in ns:
        R,c=world(p,*C[n]); cam=topose(R,c); w=eng.shot('s',cam,preset); u=v.undistort(img[n],v.FOV,v.K1); rows.append(np.hstack([u,v.overlay(u,w),w.rgb])); print(n,round(n/29.97-1,1),np.round(cam,2),'eye',round(cam[2]-w.ground,2))
    cv2.imwrite(S+clip+'_sim.jpg',np.vstack(rows)); eng.close(); return p
def from_poses(clip,poses):
    """first guess from cameras known for a few frames: {n: [x,y,z,yaw,pitch,fov,roll]}"""
    C=cams(S+clip+'_sfm/0'); M=sum(v.basis(q[3],q[4],q[6]).T@C[n][0] for n,q in poses.items()); U,_,Vt=np.linalg.svd(M); R=U@np.diag([1,1,np.linalg.det(U@Vt)])@Vt; X=np.array([R@C[n][1] for n in poses]); Y=np.array([q[:3] for q in poses.values()]); xm,ym=X.mean(0),Y.mean(0); s=max(.05,((X-xm)*(Y-ym)).sum()/((X-xm)**2).sum()); return dict(s=s,R=R,t=ym-s*xm)
if __name__=='__main__':
    P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/poses_pool.json')); clip=sys.argv[1]; ns=[int(q) for q in sys.argv[2].split(',')]
    if clip=='fr': z=np.load(S+'fr_sim0.npz'); p=dict(s=float(z['s']),R=z['R'],t=z['t'])
    else: C=cams(S+clip+'_sfm/0'); p=from_poses(clip,{int((int(s)+1)*29.97):q for s,q in P.items() if int((int(s)+1)*29.97) in C})
    print('start',p['s'],p['t']); run(clip,ns,p)
