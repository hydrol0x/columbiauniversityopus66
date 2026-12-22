# c.py OUT VIEW U V W [H] [before]: film | ours cut-outs from saved pictures (4K pixels)
import sys,os,cv2,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); sys.argv,a=[sys.argv[0]],sys.argv[1:]; os.chdir('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a56a5d1cf919fb7a4')
import film as F
def filmim(q):
    f,s=F.view(q); p=f'{S}butler4k_l/f/{f}_{s}.png'
    if not os.path.exists(p): cv2.imwrite(p,F.film(f,s))
    return cv2.imread(p)
o,q,U,V,w=a[:5]; U,V,w=map(int,(U,V,w)); h=int(a[5]) if len(a)>5 else w*3//4; x=min(max(0,U-w//2),3840-w); y=min(max(0,V-h//2),2160-h)
L=[filmim(q)]; f,s=F.view(q)
for d in (['o'] if 'f' not in a else [])+(['b'] if 'b' in a else []):
    p=f'{S}butler4k/{d}/{f}_{s}.jpg'
    if os.path.exists(p): i=cv2.imread(p); L.append(i if i.shape[1]==3840 else cv2.resize(i,(3840,2160)))
L=[i[y:y+h,x:x+w] for i in L]; t=1
if w*len(L)<1200 and h<900: t=min(1800/(w*len(L)),1500/h)
L=[cv2.resize(i,None,fx=t,fy=t,interpolation=cv2.INTER_CUBIC) for i in L]
cv2.imwrite(o,np.hstack(L) if (w*len(L))<h*len(L)*1.6 else np.vstack(L),[1,93])
