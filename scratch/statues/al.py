import pycolmap,numpy as np,json,sys,math
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
def cams(rec):
    C={}
    for i,im in rec.images.items():
        T=im.cam_from_world().matrix(); R=T[:,:3]; C[int(im.name[1:7])]=(R,-R.T@T[:,3])
    return C
if __name__=='__main__':
    d=sys.argv[1]; rec=pycolmap.Reconstruction(d+'_sfm/0'); C=cams(rec); P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/poses_pool.json')); A=[]
    for s,p in P.items():
        n=int((int(s)+1)*29.97)
        if n in C: A.append((int(s),C[n],np.array(p)))
    print('anchors',[a[0] for a in A])
    # rotation from camera orientations, then scale+shift
    M=sum(basis(*p[[3,4,6]]).T@R for _,(R,c),p in A); U,_,Vt=np.linalg.svd(M); Q=U@np.diag([1,1,np.linalg.det(U@Vt)])@Vt
    for s,(R,c),p in A: d_=basis(*p[[3,4,6]]).T@R@Q.T; print(s,'rot err',round(math.degrees(math.acos(min(1,(np.trace(d_)-1)/2))),2))
    X=np.array([Q@c for _,(R,c),p in A]); Y=np.array([p[:3] for *_,p in A]); xm,ym=X.mean(0),Y.mean(0); sc=((X-xm)*(Y-ym)).sum()/((X-xm)**2).sum(); t=ym-sc*xm; print('scale',sc); print(np.round(sc*X+t-Y,2))
