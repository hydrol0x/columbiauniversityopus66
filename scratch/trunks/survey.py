import sys,json,numpy as np,cv2,os
sys.argv=['film.py']; S='/tmp/claude-0/s/948675706019/scratchpad/'; exec(open(S+'film.py').read().split("if __name__")[0])
T=json.load(open(R+'/assets/world/features.json'))['trees']; z=np.load(REF+'index.npz'); out={}
seen=[]
for t in T:
    if not any(np.hypot(t[0]-o[0],t[1]-o[1])<.9 for o in seen): seen.append(t)
T=seen
XY=np.array([[t[0],t[1],t[4]+1.4] for t in T],float); best_={}
for f in [g for g in ['tour','oct23','feb21','kid'] if g+'_s' in z]:
    ss,X=z[f+'_s'],z[f+'_x']; P=poses(f); lens(f); size(3840,2160)
    for i,s in enumerate(ss):
        c=P.get(str(s))
        if c is None: continue
        uv,d=v.project(XY,c); r=np.linalg.norm(XY-np.array(c[:3]),axis=1); w=v.focal(c[5])/r
        for k in np.nonzero((np.asarray(d)>.5)&(r<22)&(uv[:,0]>150)&(uv[:,0]<3690)&(uv[:,1]>-200)&(uv[:,1]<2300))[0]:
            u,q=uv[k]; q=min(max(q,30),2130); a=X[i,max(0,int(q/24)-1):int(q/24)+2,max(0,int(u/24)-1):int(u/24)+2].reshape(-1,3); dd=np.linalg.norm(a-np.array(c[:3]),axis=1)
            if np.nanmax(np.where(np.isfinite(dd),dd,9e9))<r[k]*.93-.4: continue
            best_.setdefault(int(k),[]).append((float(r[k]),f,int(s),float(u),float(uv[k][1])))
for k in best_: best_[k].sort()
json.dump({'T':T,'best':best_},open(S+'trunks/survey.json','w')); print(len(best_))
ks=sorted(best_,key=lambda k:best_[k][0][0]); print([ (T[k][3][:18],T[k][0],T[k][1],T[k][2],[ (round(b[0],1),b[1],b[2]) for b in best_[k][:1]]) for k in ks[:200]])
