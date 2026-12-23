import sys,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path[:0]=['/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools']
import video_match as v
v.W,v.H=640,360; C={'254':[-0.184,-57.443,46.569,87.783,18.35,55.5,-0.454],'240':[-0.098,-56.328,46.737,86.337,1.732,55.5,-0.821]}
def ray(c,X,Y):
    f=v.focal(c[5]); d=np.array([X/6-320,Y/6-180])/f; p=d.copy()
    for _ in range(20): p=p-(v.distort(p[None],v.K1)[0]-d)
    r=np.r_[p,1]@v.basis(c[3],c[4],c[6]); return np.array(c[:3]),r
for n,X,L in (('254',1180,dict(nose=1749,back=1738,foot=1728,riser=1708,next=1787)),('254',2560,dict(nose=1759,back=1748,foot=1738,riser=1718,next=1798)),('240',760,dict(nose=1211,back=1196,foot=1177,riser=1155,next=1255)),('240',2560,dict(nose=1250,back=1234,foot=1213,riser=1193))):
    for k,y in L.items():
        o,r=ray(C[n],X,y); YY={'nose':-49.76,'back':-49.33,'foot':-43.,'riser':-43.,'next':-50.27}[k]; t=(YY-o[1])/r[1]; print(n,X,k,'z at y=%.2f: %.3f'%(YY,o[2]+r[2]*t),'| slope %.4f'%(r[2]/r[1]))
print()
q=lambda x,y:(520+x/.8,1240+y/.8)
def onz(c,X,Y,z): o,r=ray(c,X,Y); t=(z-o[2])/r[2]; return (o+r*t)
for nm,p,z in (('cheekL front foot',(300,440),45.70),('cheekL inner',(385,441),45.70),('cheekR front foot',(1620,440),45.70),('cheekR top front',(1620,412),None),('slab left back',(270,443),45.70),('slab right back',(1637,443),45.70)):
    if z: w=onz(C['240'],*q(*p),z); print(nm,np.round(w-[-.15,-52.645,45.249],3))
