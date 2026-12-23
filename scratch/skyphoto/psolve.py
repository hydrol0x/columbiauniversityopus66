# psolve.py IDS...: cameras of the photographs. Our views are drawn through $SLOT from a list that holds only positions; the photographs are matched here and never leave this machine.
import time,sys,os,json,math,subprocess,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; T='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a6fea89aec3864285/'; os.environ['ELOFTR']=S+'match/eloftr_outdoor_opt.onnx'; sys.path.insert(0,T+'tools'); import video_match as v
v.W,v.H=640,360; J=json.load(open(S+'ownphotos/list.json')); CF=S+'skyphoto/cams.json'; C=json.load(open(CF)) if os.path.exists(CF) else {}
def fov(i): w,h=eval(J[i][2]); return 2*math.degrees(math.atan(17.3/float(J[i][3] if float(J[i][3])>10 else 24)*h/max(w,h)))
def photo(i): a=cv2.imread(S+'ownphotos/img/'+J[i][1]); k=360/a.shape[0]; a=cv2.resize(a,(int(a.shape[1]*k+.5),360),interpolation=cv2.INTER_AREA); b=np.zeros((360,640,3),np.uint8); w=min(640,a.shape[1]); x=(a.shape[1]-w)//2; b[:,(640-w)//2:(640-w)//2+w]=a[:,x:x+w]; return b
def draw(cams,light='overcast'):      # -> views, in one go
    d=S+'skytime/ps'; open(S+'skytime/ps.txt','w').write(''.join('v%03d %s %s\n'%(k,light if isinstance(light,str) else light[k],' '.join('%.4f'%q for q in c)) for k,c in enumerate(cams)))
    open(S+'skytime/ps.sh','w').write('#!/bin/bash\n# morningside xvfb-run\nexport MEASURE=1; exec %sskytime/shots.sh %sskytime/ps.txt %sskytime/ps 640 360 4 512\n'%(S,S,S)); os.chmod(S+'skytime/ps.sh',0o755); subprocess.run('rm -rf %s; %sslot %sskytime/ps.sh > %sskytime/ps.log 2>&1'%(d,S,S,S),shell=True,cwd=T); 
    while not all(os.path.exists(d+'/v%03d.msr'%k) for k in range(len(cams))): print('again',flush=True); time.sleep(5); subprocess.run('%sslot %sskytime/ps.sh > %sskytime/ps.log 2>&1'%(S,S,S),shell=True,cwd=T)
    return [v.read(d+'/v%03d'%k) for k in range(len(cams))]
def one(vw,img,cam):
    p,q,c=v.match(vw.rgb,img); xi,yi=np.clip(p.astype(int),0,[639,359]).T; z=vw.z[yi,xi]; g=(z>.5)&(z<900)&(img[np.clip(q[:,1].astype(int),0,359),np.clip(q[:,0].astype(int),0,639)].sum(1)>0)
    cam=np.array(vw.cam); cam[3:5]=np.degrees(cam[3:5]); cam[6]=math.degrees(cam[6])
    if g.sum()<24: return cam,int(g.sum()),0,99.
    P=v.unproject(p[g],z[g],cam); uv=q[g]; f=v.focal(cam[5]); K=np.array([[f,0,320],[0,f,180],[0,0,1]]); ok,rv,tv,inl=cv2.solvePnPRansac(P.astype(float),uv.astype(float),K,None,reprojectionError=7.,iterationsCount=3000,confidence=.999,flags=cv2.SOLVEPNP_SQPNP); best=(cam,int(g.sum()),0,99.)
    cs=[cam]
    if ok and inl is not None and len(inl)>12:
        R=cv2.Rodrigues(rv)[0]; pos=(-R.T@tv).ravel(); fw=R[2]; yaw=math.degrees(math.atan2(fw[1],fw[0])); pit=math.degrees(math.asin(np.clip(fw[2],-1,1))); b0=v.basis(yaw,pit,0); r=math.degrees(math.atan2(np.dot(R[0],b0[1]),np.dot(R[0],b0[0])))
        if abs(pos[2]-vw.ground)<30 and np.linalg.norm(pos-cam[:3])<90: cs+= [np.array([*pos,yaw,pit,cam[5],s]) for s in (r,-r)]
    for c0 in cs:
        c2,_,r=v.fit(P,uv,c0,0.,1); n=int((r<4).sum())
        if n>best[2]: best=(c2,int(g.sum()),n,float(np.median(r)))
    return best
if __name__=='__main__':
    G=json.load(open(S+'skyphoto/guess.json')); ids=[int(a) for a in sys.argv[1:]]; L=[];own=[]
    for i in ids:
        for g in ([C[str(i)]['cam'][:2]+[C[str(i)]['cam'][3],C[str(i)]['cam'][2],C[str(i)]['cam'][4],C[str(i)]['cam'][5]]] if str(i) in C and C[str(i)]['inl']>60 else G[str(i)]): L.append([g[0],g[1],g[3] if len(g)>3 else 1.7,g[2],g[4] if len(g)>4 else 5,g[5] if len(g)>5 else fov(i),0]); own.append(i)
    im={i:photo(i) for i in ids}
    for it in range(3):
        V=draw(L); best={}
        for k,(w,i) in enumerate(zip(V,own)):
            r=one(w,im[i],L[k])
            if i not in best or r[2]>best[i][2]: best[i]=r
        L=[];own=[]
        for i,r in best.items():
            print('round %d photo %d: %d matches, %d inliers, median %.1f px, cam %s'%(it,i,r[1],r[2],r[3],np.round(r[0],2).tolist()),flush=True)
            if r[2]>25: L.append([float(q) for q in r[0]]); own.append(i)
            if r[2]>40 and (str(i) not in C or r[2]>=C[str(i)]['inl']*.8): C[str(i)]=dict(cam=[float(q) for q in r[0]],inl=r[2],n=r[1],res=r[3])
        json.dump(C,open(CF,'w'),indent=0)
        if not L: break
