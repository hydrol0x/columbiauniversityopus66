import sys,os,cv2,numpy as np,json
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad/'; K=json.load(open(S+'poses_pool.json')); O=S+'even/'; os.makedirs(O,exist_ok=True)
pre=sys.argv[1].split(','); secs=sys.argv[2:]; eng=v.Engine(O+'w',tex=512,frames=5); lin=lambda c:(c/255.)**2.2; rows=[]; Q={p:[] for p in pre}
for s in secs:
    u=v.undistort(cv2.imread(S+f'all/f_{int(s)//2+1:04d}.jpg'),v.FOV,v.K1); row=[u]
    for p in pre:
        w=eng.shot('s',K[s],v.light(s) if p=='auto' else p); r=w.rgb; c,e,_,_=v.score(u,r); u2,r2=lin(cv2.GaussianBlur(u,(0,0),2).astype(float))[...,::-1],lin(cv2.GaussianBlur(r,(0,0),2).astype(float))[...,::-1]
        ob=(w.z>0)&(w.z<60)&(u.max(-1)>12)&(r.max(-1)>12); q=np.exp(np.median(np.log(u2[ob]+1e-4)-np.log(r2[ob]+1e-4),0)); sk=(w.z<=0); a=[np.median(x[sk],0) if sk.sum()>1000 else np.full(3,np.nan) for x in (u2,r2)]
        Q[p].append([c,e,*q,*a[0],*a[1]]); row.append(r); print(s,p,'colour %.1f struct %.2f'%(c,e),'obj film/render',np.round(q,2),'sky film',np.round(a[0],2),'ours',np.round(a[1],2),flush=True)
    rows.append(np.hstack(row))
eng.close(); [print(p,np.round(np.nanmean(np.array(Q[p]),0),2)) for p in pre]
cv2.imwrite(O+'sheet.jpg',cv2.resize(np.vstack(rows),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA))
