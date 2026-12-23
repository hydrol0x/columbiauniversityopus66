"""depths of the parts of Bellerophon: front point (X, Z) on the plane + film pixel (column) in the bv pictures of 996 / 994 / 1012 -> d, with the plate as anchor"""
import sys,json,numpy as np
sys.path[:0]=['/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools']; import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad/'; P=json.load(open(S+'refvid/tour.poses.json')); CAM=np.array([5.81,-24.3,-6.71]); pos=np.array([158.15,-64.5,57.0]); H=800; m=5.2
def loc(X,Z,d): return CAM+(np.array([X,0,Z])-CAM)*(1+d/24.3)
def col(k,X,Z,d):
    c=P[k]; w=lambda l: pos+np.array([l[1],-l[0],l[2]]); px,zz=v.project(np.array([pos+[0,0,3.7]]),c); e=m*v.focal(c[5])/zz[0]; q,_=v.project(np.array([w(loc(X,Z,d))]),c); return (q[0]-px[0])/e*H/2+H/2
F={'tail tips':(-2.5,6.8,(335,None,1652)) ,'tail left':(-2.88,6.4,(255,150,None)),'near hoof end':(-4.5,3.35,(250,None,None)),'near leg waist':(-3.05,3.65,(None,None,None)),'far hoof':(-4.2,4.0,(70,None,5)),'wing top':(.6,7.5,(430,315,305)),'wing back':(1.75,5.9,(565,455,402)),'ball':(-.95,3.45,(455,325,335)),'fan low left':(-2.4,1.5,(370,215,235)),'fan bottom':(-1.4,1.15,(400,275,250)),'mane r':(2.7,3.0,(None,600,None)),'flying lock1':(2.66,4.1,(None,575,None)),'low hoof':(4.55,.68,(705,712,538)),'up hoof':(4.78,1.65,(717,None,552)),'left foot':(-.35,.1,(395,None,245)),'right toe':(1.45,.05,(None,470,None)),'trunk rump':(-1.6,5.1,(None,None,None)),'head':(.8,2.5,(None,515,None))}
A={'996':(1.65,-.05,565),'1012':(1.65,-.05,490),'994':(1.65,-.05,None)}
for i,k in enumerate(('996','1012','994')):
    a=[col(k,X,-.02,0)[0] for X in (-1.25,1.65)]; import itertools
    th=np.linspace(0,6.283,90); pc=[]
    for t in th:
        l=np.array([.2+1.42*np.cos(t),1.42*np.sin(t),-.05]); c=P[k]; w=pos+np.array([l[1],-l[0],l[2]]); px,zz=v.project(np.array([pos+[0,0,3.7]]),c); e=m*v.focal(c[5])/zz[0]; q,_=v.project(w[None],c); pc.append((q[0,0]-px[0,0])/e*H/2+H/2)
    print(k,'plate columns',round(min(pc)),round(max(pc)))
SH={'996':565-542,'1012':490-575,'994':375-512}
if len(sys.argv)>1: SH=dict(zip(('996','1012','994'),map(float,sys.argv[1:])))
for n,(X,Z,q) in F.items():
    o=[]
    for k,u in zip(('996','1012','994'),q):
        if u is None: o.append('   - '); continue
        if u>800: u-=1600
        D=np.linspace(-4,4,161); C=np.array([col(k,X,Z,d)[0] for d in D]); o.append('%5.2f'%D[np.abs(C+SH[k]-u).argmin()])
    print('%-16s'%n,*o)
