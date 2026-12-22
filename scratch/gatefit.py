from tri import *
from scipy.optimize import least_squares
# unknown gate: symmetric about y=C.  names -> (x, offset from C, z) with sign from the side; frames 0,4,20,22
C0=-104.9; G0=40.18
KERB=[(0,1,260,248),(0,1,300,231),(0,-1,410,253),(0,-1,385,240),(4,-1,204,243),(4,1,60,237),(4,1,98,221)]
def zw(x): return float(np.interp(x,[-127,-95,-47],[40.05,40.55,41.7]))
frames=[0,4,20,22]; cam0={0:[-128,-104.9,42,0,8,0],4:[-128,-106,42,-28,8,0],20:[-127,-105,42,60,8,0],22:[-127,-105,42,55,25,0]}
# shared shape parameters
names=['xl','dl','zl','xu','du','zu','xs','ds','zhead','zfoot','xsh']   # lantern, urn centre, statue
p0=[-119,4.6,44.8,-119.5,9.5,46.6,-120.6,9.5,45.0,42.0,0]
VX=[('lamp',0,-1,449,108),('lamp',0,1,228,109),('urn',0,1,69,29),('head',0,1,25,90),('foot',0,1,25,202),
    ('lamp',4,-1,249,107),('urn',4,-1,390,50),('head',4,-1,413,118),('foot',4,-1,415,207),
    ('lamp',20,1,632,104),('urn',20,1,447,90),('head',20,1,427,152),('foot',20,1,434,254),
    ('lamp',22,1,537,253),('urn',22,1,375,230),('head',22,1,364,310),
    ('pbase',0,1,222,276),('pbase',0,-1,458,277),('pbase',4,-1,245,269),('sbase',4,-1,424,268),('sbase',0,1,28,269),('pul',4,0,530,257),('pulz',4,0,527,107),('dod',22,0,282,45),('dodm',22,0,262,280),('dod2',20,0,363,None),
    ('far',0,0,337,205),('far',4,0,128,206)]
def proj(cam,X):
    q=np.array(list(cam[:5])+[55.5,cam[5]],float); uv,z=v.project(np.array([X],float),q,v.K1); return uv[0]
def pts(p,n,s):
    if n=='lamp': return (p[0],C0+s*p[1],p[2])
    if n=='urn': return (p[3],C0+s*p[4],p[5])
    if n=='head': return (p[6],C0+s*p[7],p[8])
    if n=='foot': return (p[6],C0+s*p[7],p[9])
    if n=='pbase': return (p[0]-.45,C0+s*p[1],G0+.05)
    if n=='sbase': return (p[6]-.5,C0+s*p[7],G0+.05)
def res(q):
    p=q[:len(p0)]; cams={f:q[len(p0)+6*i:len(p0)+6*i+6] for i,f in enumerate(frames)}; r=[]
    for n,f,s,u,w in VX:
        if n in('lamp','urn','head','foot','pbase','sbase'): X=pts(p,n,s)
        elif n=='pul': X=(-117.8,-120.9,40.5)
        elif n=='pulz': X=(-117.8,-120.9,q[-1])
        elif n=='dod': X=(-117.8,-88.9,60)
        elif n=='dodm': X=(-117.8,-88.9,48)
        elif n=='dod2': X=(-117.8,-88.9,50)
        elif n=='far': X=(300,C0,44)
        a=proj(cams[f],X); k=.35 if n in('dod','dodm','dod2') else 1
        r.append((a[0]-u)*(1 if n!='far' else .7)); 
        if w is not None and n not in('dod','dodm'): r.append((a[1]-w)*(1 if n!='far' else .4))
    for f in frames: r.append((cams[f][2]-(zw(cams[f][0])+1.62))*8); r.append(cams[f][5]*1.0)
    for f,sd,u,w in KERB:      # the kerbs of the walk are known from the aerial survey: the ray must land on y = -101.5 / -108
        c=cams[f]; P['tmp']=[*c[:5],55.5,c[5]]; o,d=ray('tmp',u,w); y=-101.5 if sd>0 else -108.; t=(y-o[1])/d[1]; X=o+d*np.clip(t,1,200); zz=zw(X[0])+.12; r.append((X[2]-zz)*342/max(3,X[0]-o[0]))
    r+= [(cams[0][k]-cams[4][k])*3 for k in(0,1)]+[(cams[20][k]-cams[22][k])*3 for k in(0,1)]+[(p[3]-p[0])*.5]
    return np.array(r)
if __name__=='__main__':
    q=np.array(p0+sum([cam0[f] for f in frames],[])+[47.],float); lo=q-np.inf; hi=q+np.inf
    lo[0]=-122; hi[0]=-115; lo[3]=-123; hi[3]=-115; lo[6]=-124; hi[6]=-116; lo[1]=2.5; lo[4]=6; lo[7]=6
    for i in range(4): lo[len(p0)+6*i]=-136; hi[len(p0)+6*i]=-122.5
    a=least_squares(res,q,loss='soft_l1',f_scale=2,max_nfev=600,bounds=(lo,hi),x_scale=1)
    for n,b in zip(names,a.x): print(n,round(b,2),end='  ')
    print('\nPulitzer string course z',round(a.x[-1],2)); r=res(a.x); print('median',round(float(np.median(abs(r))),2),'max',np.round(np.sort(abs(r))[-8:],1))
    for i,f in enumerate(frames): print(f,np.round(a.x[len(p0)+6*i:len(p0)+6*i+6],2))
    for n,f,sd,u,w in VX:
        c=a.x[len(p0)+6*frames.index(f):][:6]
        if n in('lamp','urn','head','foot','pbase','sbase'): X=pts(a.x,n,sd)
        else: X={'pul':(-117.8,-120.9,40.5),'pulz':(-117.8,-120.9,a.x[-1]),'dod':(-117.8,-88.9,60),'dodm':(-117.8,-88.9,48),'dod2':(-117.8,-88.9,50),'far':(300,C0,44)}[n]
        print(n,f,sd,(u,w),np.round(proj(c,X),0))
    np.save('/tmp/claude-0/s/948675706019/scratchpad/gatefit.npy',a.x)
