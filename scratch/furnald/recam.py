import json,math,numpy as np
from scipy.optimize import least_squares
W,H=640,360; F=H/2/math.tan(math.radians(55.5)/2)
def B(a,b,r):
    f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
def pj(c,P): q=(P-np.array(c[:3]))@B(*np.radians([c[3],c[4],c[5]])).T; return np.c_[q[:,0]/q[:,2]*F+320,q[:,1]/q[:,2]*F+180],q[:,2]
def pts(o):
    XN,XS,XR,XP,YN,YA,YB,YS,YC,in4,out4,r,c1,c2,lo=o; R=[]; T=[]
    for c,X,k in ((YA+c1,XN,'N'),(YS+c2,XS,'S')):
        for d in (-out4,-in4,in4,out4):
            for h in (-.57,.57):
                for z in (49.6,51.6,55.6,57.4,61.7,63.5): R.append((X,c+d+h,z)); T.append(k)
                for z in (40.8,42.5,43.7,45.3): R.append((X+lo,c+d+h,z)); T.append(k)
    for d in (-r[2],-r[1],-r[0],0,*r):
        for z in (49.6,51.6,55.6,57.4,61.7,63.5): R+= [(XR,YC+d-.57,z),(XR,YC+d+.57,z)]; T+=['R','R']
    for d in (-3.78,0,3.78):
        for a in (-1.08,1.08): 
            for z in (40.9,42.5,44): R.append((XP,YC+d+a,z)); T.append('P')
        R.append((XP,YC+d,45.04)); T.append('P')
    for d in (-7.96,7.96):
        for a in (-.56,.56):
            for z in (40.8,42.5,43.7,45.3): R.append((XP,YC+d+a,z)); T.append('P')
    return np.array(R),np.array(T)
sl=0
O=pts((-98.86,-99.02,-105.68,-99.2,-144.47,-156.25,-175.03,-186.84,-165.65,.94,3.85,(2.87,5.0,7.9),5.95,5.86,0)); N=pts((-99.05,-99.10,-105.71,-99.04,-144.85,-156.65,-174.87,-186.68,-165.78,.94,3.82,(2.80,4.92,7.75),5.93,5.83,.18))
L={}
for l in open('all.txt'):
    q=l.split()
    if q and q[0].startswith('f'): L[q[0]]=[float(x) for x in q[2:]]
ba=json.load(open('ba_lidar.json'))['cams']; out=[]
for l in open('all.txt'):
    q=l.split()
    if not q: continue
    if not q[0].startswith('f'): out.append(l.strip()); continue
    k=q[0][1:]; v=[float(x) for x in q[2:]]
    c0=[v[0],v[1],v[2],v[3],v[4],v[6]]; U,z=pj(c0,O[0]); m=(z>1)&(U[:,0]>-20)&(U[:,0]<660)&(U[:,1]>-20)&(U[:,1]<380)
    # faces turned away: N wing only from east, fine
    f=lambda c:(pj(c,N[0][m])[0]-U[m]).ravel(); S=least_squares(f,c0,loss='soft_l1',f_scale=2.,x_scale=[.1,.1,.1,.5,.5,.5]); e=np.abs(S.fun).reshape(-1,2)
    if k in ba: b=ba[k]; c=[b[0],b[1],b[2]+32.93,b[3],b[4],b[6]]; tag='ba'
    else: c=list(S.x); tag='map'
    print(k,tag,m.sum(),'old',np.round(c0,2),'ba/new',np.round(c,2),'mapped',np.round(S.x,2),'res',round(float(np.median(e)),2))
    out.append(f'f{k} overcast {c[0]:.3f} {c[1]:.3f} {c[2]:.3f} {c[3]%360:.3f} {c[4]:.3f} 55.500 {c[5]:.3f}')
open('allL.txt','w').write('\n'.join(out)+'\n')
