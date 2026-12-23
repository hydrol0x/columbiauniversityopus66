import sys,json,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.argv=['x']; exec(open(S+'film.py').read().split("if __name__")[0])
def ray(f,s,u,w):
    c=cam(f,s); lens(f); size(3840,2160); B=v.basis(c[3],c[4],c[6] if len(c)>6 else 0); fo=v.focal(c[5] if len(c)>5 and c[5]>1 else v.FOV); d=np.array([(u-1920)/fo,(w-1080)/fo,1.])@B; return np.array(c[:3]),d
def proj(f,s,p):
    c=cam(f,s); lens(f); size(3840,2160); B=v.basis(c[3],c[4],c[6] if len(c)>6 else 0); fo=v.focal(c[5] if len(c)>5 and c[5]>1 else v.FOV); q=B@(np.array(p)-np.array(c[:3])); return q[0]/q[2]*fo+1920,q[1]/q[2]*fo+1080
print('check',proj('tour','414',(-74,36,47)),'want 1441 1233',proj('tour','406',(-74,36,47)),'want 2903 1527')
O=[ray('tour','414',1698,1248),ray('tour','406',3150,1556)]
(a,p),(b,q)=O; M=np.array([p[:2],-q[:2]]).T; t=np.linalg.solve(M,(b-a)[:2]); print('crossing',a+p*t[0],b+q*t[1],'dist',t)
for a,p in O:
    for z in (45.7,45.9,46.1): t=(z-a[2])/p[2]; print('ground',z,(a+p*t).round(2))
print('---')
def bear(f,s,u): a,p=ray(f,s,u,1080); n=np.array([-p[1],p[0]])/np.hypot(p[0],p[1]); return a[:2],n
def solve(L):
    A=np.array([bear(*l)[1] for l in L]); b=np.array([bear(*l)[1]@bear(*l)[0] for l in L]); x=np.linalg.lstsq(A,b,rcond=None)[0]; return x,(A@x-b)
for nm,L in {'all a':[('tour','414',1698),('tour','406',3150),('tour','434',1812),('feb21','394',1475),('feb21','386',2640)],'all b':[('tour','414',1698),('tour','406',3150),('tour','434',1812),('feb21','394',1475),('feb21','386',2770)],
 'tour':[('tour','414',1698),('tour','406',3150),('tour','434',1812)],'414+434':[('tour','414',1698),('tour','434',1812)],'406+434':[('tour','406',3150),('tour','434',1812)],'434+394':[('tour','434',1812),('feb21','394',1475)],'434+386a':[('tour','434',1812),('feb21','386',2640)],'434+386b':[('tour','434',1812),('feb21','386',2770)],'feb front tree':[('feb21','394',1370),('feb21','386',2945)],'feb slender':[('feb21','394',2140),('feb21','386',3407)]}.items():
    x,r=solve(L); print(nm,x.round(2),'miss m',r.round(2))
