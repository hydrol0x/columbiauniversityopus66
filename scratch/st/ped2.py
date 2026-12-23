# cameras of tour 234, 266 and kid 206 from the pedestal's corners (positions only), as in ped.py; the lens is that of video_match.py
import sys,json,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/st'); import ped; from ped import *
q=np.load('/tmp/claude-0/s/948675706019/scratchpad/st/ped.npy'); D=dict(zip(K,q[12:])); print({k:round(float(a),3) for k,a in D.items()})
b=D['lz']+D['lh']/2
def P3(e): # extra: marble depth, plinth depth
    P=pts(D); md,pd=e; m,s,h=D['mw'],D['ms'],D['mh']; p,t=D['pw'],D['ps']
    for a,x in (('L',-m),('R',m)): P['mB'+a+'b']=(x,s+md,0); P['mT'+a+'b']=(x,s+md,h)
    for a,x in (('L',-p),('R',p)): P['pB'+a+'b']=(x,t+pd,h); P['pT'+a+'b']=(x,t+pd,h+D['ph'])
    return P
V2={'tour234':(55.5,dict(pTLb=(2510,1567),pBLb=(2510,1587),pTR=(3348,1553),pBR=(3350,1576),mBLb=(2506,1682),mBR=(3358,1677),mTR=(3353,1582),bTL=(2993,1697),l0=(3112,1862),l1=(3366,1846))),
    'tour266':(55.5,dict(bTR=(1971,1502),bBR=(1971,1737),bBL=(1815,1682),mBRb=(2431,1498),mTRb=(2434,1420),mTL=(1836,1420),mBL=(1845,1487),pTRb=(2417,1402),pBRb=(2417,1418),pBL=(1840,1417),l0=(1836,1600),l1=(1936,1618))),
    'kid206':(58.,dict(pTL=(1217,1356),pTR=(2682,1324),pBL=(1217,1407),pBR=(2682,1377),mTL=(1198,1409),mTR=(2708,1378),mBL=(1182,1674),mBR=(2730,1652),jLT=(1350,1681),jRT=(2544,1665),bTR=(2841,1658),l0=(1366,2127),l1=(2547,2127),g0=(1868,2127),g1=(1974,2127)))}
O=np.array((-.15,-52.645-1.40*.664,45.249+(.68+1.24)*.664))
def proj2(X,c,F): 
    x,y,z,yaw,pit,rol=c; X=np.asarray(X)-(x,y,z); a,b_,r=np.radians((yaw,pit,rol)); f=np.array([np.cos(b_)*np.cos(a),np.cos(b_)*np.sin(a),np.sin(b_)]); R=np.array([np.sin(a),-np.cos(a),0]); U=np.cross(R,f); cr,sr=np.cos(r),np.sin(r); R,U=R*cr+U*sr,U*cr-R*sr; q=X@f; return 1920+F*(X@R)/q,1080-F*(X@U)/q
N=list(V2); C={'tour234':[-5.394,-57.837,46.577,65.339,15.367,55.5,-0.255],'tour266':[8.764,-56.525,46.825,160.751,10.034,55.5,.137],'kid206':[-.067,-56.407,46.601,92.977,12.961,58,.856]}
def foc(fov): return v.focal(fov)*6
def res2(p,full=0):
    P=P3(p[18:20]); o=[]; a=[]
    for i,n in enumerate(N):
        fov,m=V2[n]
        for k,(u,w) in m.items(): x,y=proj2(P[k],p[6*i:6*i+6],foc(fov)); o+=[x-u,y-w]
        c=C[n]; a+=[(p[6*i+3]-c[3])*4,(p[6*i+4]-c[4])*4,(p[6*i+5]+c[6])*4]
    return np.array(o) if full else np.r_[np.array(o)/1.5,a,(p[18:20]-(1.59,1.50))*8]
p0=[]; 
for n in N: c=C[n]; p0+=[c[0]-O[0],c[1]-O[1],c[2]-O[2],c[3],c[4],-c[6]]
r=least_squares(res2,np.r_[p0,1.59,1.5],loss='soft_l1',x_scale='jac',max_nfev=500); e=res2(r.x,1); i=0
for n in N: k=len(V2[n][1])*2; print(n,'rms',round(float(np.sqrt((e[i:i+k]**2).mean())),1),np.round(e[i:i+k].reshape(-1,2)).astype(int).tolist()); i+=k
print('depths',r.x[18:]); J={}
for i,n in enumerate(N): q=r.x[6*i:6*i+6]; J[n]=[round(float(a),4) for a in (q[0]+O[0],q[1]+O[1],q[2]+O[2],q[3],q[4],V2[n][0],-q[5])]; print(n,J[n],C[n])
json.dump(J,open('/tmp/claude-0/s/948675706019/scratchpad/st/apose.json','w'))
