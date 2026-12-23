import cv2,numpy as np,sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/texbrick'); import bj
D=sys.argv[1] if len(sys.argv)>1 else 'fl'; W=bj.W; tot={}
def fw(pr): p=pr-np.median(np.r_[pr[:4],pr[-4:]]); return p.clip(0).sum()/p.max()
for f,(a,b) in W.items():
    if f.startswith(('898','1248')): continue
    i=cv2.imread(f'{bj.S}{D}/{f}.png').astype(float) if D=='fl' else np.hstack([cv2.imread(f'{bj.S}fl/{f}.png')[:,:cv2.imread(f'{bj.S}fl/{f}.png').shape[1]//2],cv2.imread(f'{bj.S}{D}/{f}.png')[:,cv2.imread(f'{bj.S}{D}/{f}.png').shape[1]//2:]]).astype(float); w=i.shape[1]//2; F=bj.stat(i[a[2]:a[3],a[0]:a[1]]); o=i[:,w:]; best=None
    for s in (0,1,2,3,4,5,6,7,8,9,10):
        l=(o/255)**2.2; l=cv2.GaussianBlur(l,(0,0),s) if s else l; O=bj.stat((l[b[2]:b[3],b[0]:b[1]]**(1/2.2))*255); d=abs(np.log(fw(O[4])/fw(F[4])))
        if best is None or d<best[0]: best=(d,s,O)
    s,O=best[1:]; rb=F[1]/O[1]; g='ch' if f[:3] in('900','898') else 'hall'; tot.setdefault(g,[]).append((rb/rb[1],F[2],O[2],F[3],O[3])); print(f'{f:15} blur {s:2} brick film/ours rg {rb[0]/rb[1]:.2f} bg {rb[2]/rb[1]:.2f} | excess film',F[2].round(2),'ours',O[2].round(2),'| peak %.2f %.2f'%(F[4].max(),O[4].max()),'spread',F[3].round(2)[[0,2]],O[3].round(2)[[0,2]])
for g,v in tot.items(): print(g,[np.median([q[k] for q in v],0).round(2).tolist() for k in range(5)])
