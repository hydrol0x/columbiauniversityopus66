import sys, os, json, re, numpy as np, cv2
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as V
S='/tmp/claude-0/s/948675706019/scratchpad'; os.chdir('/home/user/columbiauniversityopus66')
names=[n for n in re.findall(r'M_[A-Z0-9_]+', re.search(r'enum Mat[^{]*\{(.*?)\}', open('src/world.h').read(), re.S).group(1)) if n!='M_LAYERS']; G=names.index('M_GLASS')
K=json.load(open(S+'/poses_pool.json')); secs=sys.argv[2:] ; eng=V.Engine(S+'/gst',tex=512,frames=6); lin=lambda c:((c/255.)**2.2); out={}
for s in secs:
    if s not in K: continue
    u=V.undistort(cv2.imread(f"{S}/all/f_{int(s)//2+1:04d}.jpg"),V.FOV,V.K1); w=eng.shot('s',K[s]); ids=w.id[...,0].astype(int)-1; ids[w.z<=0]=-2
    e=cv2.dilate(V.outlines(w).astype(np.uint8),np.ones((3,3)))>0; g=(ids==G)&~e&(w.z<150)
    ul,rl=lin(u.astype(float)[...,::-1]),lin(w.rgb.astype(float)[...,::-1]); solid=(ids>=0)&(ids!=G)&~e
    if g.sum()<400: print(s,'few',g.sum()); continue
    y=np.array([.2126,.7152,.0722]); mu=np.median(ul[solid]@y); mr=np.median(rl[solid]@y)
    out[s]=(ul[g]/mu,rl[g]/mr); P=[5,25,50,75,95]
    print(s,int(g.sum()),'film',np.round(np.percentile(ul[g]@y/mu,P),2),'ours',np.round(np.percentile(rl[g]@y/mr,P),2),'b/r film %.2f ours %.2f'%(np.median(ul[g][:,2]/(ul[g][:,0]+1e-4)),np.median(rl[g][:,2]/(rl[g][:,0]+1e-4))),flush=True)
    p=np.hstack([u,w.rgb]); cv2.imwrite(f'{S}/gst/{sys.argv[1]}_{s}.jpg',p)
eng.close(); a=np.concatenate([o[0]@y for o in out.values()]); b=np.concatenate([o[1]@y for o in out.values()])
print('ALL film',np.round(np.percentile(a,[5,10,25,50,75,90,95]),2)); print('ALL ours',np.round(np.percentile(b,[5,10,25,50,75,90,95]),2))
