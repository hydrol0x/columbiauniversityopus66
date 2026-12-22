import sys; sys.path.insert(0,sys.path[0]); import lab; from lab import *; import cv2
sh=lab.shader; V={'full':[],'no ao':[("ao *= 1. - .5 * open;","")],'no red':[("alb *= mix(vec3(1.), vec3(1.9, 1.15, 1.25), open);","")],'no fill':[("* open * .8 * smoothstep(.70","* 0. * smoothstep(.70")] if 0 else [],'no kerb':[("alb *= 1. - .82 * j; ao *= 1. - .4 * j;","")],'open':[("float drift","open0")] if 0 else []}
O=[]; cam=[0,0,1.36,-91.4,.7,55.5,-.2]
for n,L in V.items():
    if n in('no fill','open'): continue
    def f(p,d=0,L=L):
        t=sh(p,d)
        if d==0 and p=='gbuffer.frag':
            for a,b in L: assert t.count(a)==1,a; t=t.replace(a,b)
        return t
    lab.shader=f; e=lab.Lab(gloss=[7])
    for m in ('M_DECKBRICK','M_HERRINGBONE'):
        o=e.shot(cam,[(m,-30,-40,30,10)],640,360,n=4,raw=True); print(n,m,np.median(o[200:],(0,1)).round(4),np.percentile(o[200:],5,(0,1)).round(4)); 
