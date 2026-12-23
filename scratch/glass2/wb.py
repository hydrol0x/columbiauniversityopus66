import sys,cv2,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); V=sys.argv[1]; sys.argv=[sys.argv[0]]
import film as F
S='/tmp/claude-0/s/948675706019/scratchpad/glass2/'
lin=lambda c: np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def P(im,q,pts):      # median lin colour in a small window round projected world points
    f,s=F.view(q); h,w=im.shape[:2]; F.size(w,h); uv,_=F.v.project(np.array(pts,float),F.cam(f,s)); o=[]
    for u,v in uv:
        r=max(2,w//960); c=im[int(v)-r:int(v)+r+1,int(u)-r:int(u)+r+1,::-1].reshape(-1,3)
        if len(c): o.append(np.median(c,0))
    return lin(np.median(np.array(o),0)/255).round(3) if o else None
for q in ['tour:526','drone1:184','kid:938']:
    f,s=q.split(':'); a=F.film(*F.view(q)); b=cv2.imread(S+V+f'/{f}_{int(s):04d}.png')
    # white metal band at the foot of the wall, z 59.1 ; stone of Pupin's quoins sampled by hand below
    for n,dz in (('foot band',(-.25,.2)),):
        fa=[P(a,q,[(-97.31,y,59.08+d) for y in np.arange(150,172,1.1)]) for d in (0,.3,.55)]; fb=P(b,q,[(-97.31,y,59.08) for y in np.arange(150,172,1.1)]); print(q,n,'film(dz 0,.3,.55)',*fa,'ours',fb)
