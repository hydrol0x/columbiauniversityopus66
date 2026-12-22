import json,cv2,numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
K=json.load(open(S+'poses_pool.json'))
H,W=360,640
yy,xx=np.mgrid[0:H,0:W]; px=np.stack([xx+.5,yy+.5],-1).reshape(-1,2).astype(float)
rows=[]
import os
for s in sorted(K,key=float):
    n=int(float(s)); f=S+f'full/{n:04d}'
    if not os.path.exists(f+'.npz'): continue
    z=np.load(f+'.npz')['z']; m=cv2.erode((z==0).astype(np.uint8),np.ones((7,7)))>0
    im=cv2.imread(f+'.png')[:,:,::-1]; u,r=im[:,:640].astype(float),im[:,640:].astype(float)
    m[:30,560:]=False
    lum=u@[.2126,.7152,.0722]; med=cv2.medianBlur(lum.astype(np.uint8),21).astype(float)
    m&=(lum>110)&(lum>med-14)
    if m.sum()<6000: continue
    d=v.unproject(px,np.ones(len(px)),K[s])-np.array(K[s][:3]); d/=np.linalg.norm(d,axis=1)[:,None]
    el=np.degrees(np.arcsin(d[:,2])).reshape(H,W); az=np.degrees(np.arctan2(d[:,1],d[:,0])).reshape(H,W)
    rows.append((n,m,u,r,az,el))
import pickle; pickle.dump(rows,open(S+'sky/rows.pkl','wb'))
print(len(rows))
for n,m,u,r,az,el in rows:
    p=u[m]; q=r[m]; clip=(p.min(1)>=247).mean()
    print(f"{n:5d} sky {m.mean()*100:4.0f}% az {np.median(az[m]):5.0f} el {np.percentile(el[m],5):4.0f}..{np.percentile(el[m],95):4.0f} film {p.mean(0).round()} p5 {np.percentile(p@[.2126,.7152,.0722],5):4.0f} p95 {np.percentile(p@[.2126,.7152,.0722],95):4.0f} clip {clip*100:3.0f}%  ours {q.mean(0).round()} sd film {p.std(0).round()} ours {q.std(0).round()}")
