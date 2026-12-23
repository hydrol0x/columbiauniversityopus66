from pnp import *
from vid import hit
from scipy.optimize import least_squares
X=-55.0
T3=[((87.8,137.2),(105.6,131.3)),((116.1,126.4),(140,118.3)),((152.2,113.3),(181.7,102.8))]
S3=[((80.6,169.8),(100,165.6)),((109.4,162.4),(133.9,156.7)),((144.1,153.3),(175.6,145.6))]
T2=[((80,181.1),(97.8,177.2)),((108,174.8),(131.7,168.7)),((144.1,166.1),(174.4,159.4))]
S2=[((72.2,218.7),(93.1,216.1)),((100.6,216.7),(125.6,213.3)),((136.3,212.2),(169,209))]
T1=[((71.7,231.7),(90.6,230.6)),((100.6,230),(124.2,228.3)),((136.1,227.8),(167.6,225.6))]
def model(q,free_z=True):
    c=q[:6]; c=[c[0],c[1],c[2],c[3],c[4],55.5,c[5]]; y1,w,p,z3,s3,s2,z1=q[6:13]; P=[];U=[]
    for z,rows,pad in ((z3,T3,0),(s3,S3,.08),(57.2,T2,0),(s2,S2,.08),(z1,T1,0)):
        for k,(a,b) in enumerate(rows):
            P+= [(X+(.1 if pad else 0),y1+k*p-pad,z),(X+(.1 if pad else 0),y1+k*p+w+pad,z)]; U+=[a,b]
    return c,P,U
# priors: y1 104.65, pitch 5.9, w 4.0, levels from second 418; corner line x -55, y 122.7 near u ~ 208 top
def res(q):
    c,P,U=model(q); r=(cam.project(np.array(P),c)-und(U)).ravel(); 
    pri=[(q[6]-104.7)*3,(q[7]-4.0)*6,(q[8]-5.9)*8,(q[9]-62.6)*6,(q[10]-58.6)*4,(q[11]-53.2)*8,(q[12]-51.7)*8,q[5]*.5]
    cor=cam.project([(X+.5,122.7+.5,67.8)],c)[0]-und([(213.5,36)])[0]
    return np.r_[r,pri,cor]
best=None
for x0 in (-45,-38,-30):
    for yaw in (195,205,215,225):
        s=least_squares(res,[x0,142,48.5,yaw,8,0,104.7,4,5.9,62.6,58.6,53.2,51.7],loss='soft_l1',f_scale=2)
        if best is None or s.cost<best.cost: best=s
q=best.x; print(best.cost,np.round(q,2)); print(np.round(res(q)[:30].reshape(-1,2),1).tolist(),np.round(res(q)[30:],1))
d=[*q[:5],55.5,q[5]]; j=json.load(open(P)); j['528']=[float(v) for v in d]; json.dump(j,open(P,'w'))
