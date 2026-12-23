"""Curl from hand-read outlines in four frames with the consistent cameras of the clip"""
import sys,cv2,numpy as np,time
import simjob as J
from curl0 import stations,beam,project
z=np.load('fc_sim.npz'); p=dict(s=float(z['s']),R=z['R'],t=z['t']); C=J.cams(J.S+'fc_sfm/0')
O={11358:[(301,164),(319,174),(337,184),(337,175),(339,168),(345,163),(353,159),(362,155),(373.5,152),(377,160),(380,170),(378,181),(376,190),(381,179),(406.4,174.6),(414,195.7),(409,206),(406.4,214.3),(395,217),(380,216),(365,213),(345,211),(322,210),(308,200),(297,193),(290,188),(290,175)],
11449:[(36.3,243.5),(68,263),(100.8,283.3),(97,278),(98,270),(103,260),(112,250),(124,243),(140,241),(153.5,240),(155,250),(156,262),(151,280),(154,288),(159,292),(168,290),(177.5,276),(211,272.5),(220,298),(220,301),(202.5,320),(197,327),(182,330),(160,328),(140,326),(130,322),(100,322),(83,323),(58,319),(33,307.5),(17,295),(0,288),(2,275),(4,267)],
11238:[(250.6,195),(239,200),(239,210),(246,217.5),(259,226),(270,231),(280,233.7),(300,237.5),(317.5,238.7),(325,235),(325,225),(324,210),(321,203),(311,204),(310.6,199),(310,191),(307,184),(300,186),(290,191),(280,196),(272.5,205),(271,208.7)],
11178:[(132.5,204.4),(120.6,213.7),(120.6,221),(140,236),(150,242.5),(160,244),(180,246),(197.5,247.5),(207,245),(208,234),(207.5,221),(205,215),(202,214),(200.6,209),(199,199),(195,195),(185,198),(175,203),(166,209),(160,215),(158,220)]}
# corners of the lit cap of the short end (top left, top right, bottom right, bottom left), the top and left corner of the long arm's end, the crest's tip
CAP={11358:[(382,180),(406.4,174.6),(414,195.7),(389.5,202)],11449:[(180,276),(211,272.5),(220,299),(188,309)],11238:[(303,205),(321,203),(324.5,221),(305,223.5)],11178:[(183,216.5),(205,215),(208,232.5),(186,234.5)]}
ARM={11358:[(301,164),(290,175)],11449:[(36.3,243.5),(4,267)],11178:[(132.5,204.4),(120.6,213.7)]}
CR={11358:(373.5,152),11449:(153.5,240),11238:(307,184),11178:(196,194.5)}
def full(cam): f=180/np.tan(np.radians(cam[5])/2); return f
cams={n:J.topose(*J.world(p,*C[n])) for n in O}
MS={}; T={}
SS=2
def poly(pts):
    m=np.zeros((360,640),np.uint8); cv2.fillPoly(m,[np.round(np.array(pts)*16).astype(np.int32)],1,shift=4); return m
for n in O: a=np.array(O[n]); x0,y0=np.maximum(a.min(0).astype(int)-24,0); x1,y1=a.max(0).astype(int)+24; MS[n]=(slice(y0,y1),slice(x0,x1)); T[n]=poly(O[n])
def pmask(K,cam,h):
    Q=project(beam(K,h),cam); m=np.zeros((360,640),np.uint8)
    for i in range(len(Q)-1): cv2.fillConvexPoly(m,cv2.convexHull(np.round(np.r_[Q[i],Q[i+1]]*16).astype(np.int32)),1,shift=4)
    return m,Q
soft=lambda m,n: cv2.GaussianBlur(m[MS[n]].astype(np.float32),(0,0),2.)[::2,::2]
TS={n:soft(T[n],n) for n in O}
def iou(K,h): return {round(n/29.97-1): round(float((pmask(K,cams[n],h)[0]&T[n]).sum()/(pmask(K,cams[n],h)[0]|T[n]).sum()),3) for n in O}
def tri(ob):
    A=[];b=[]
    for n,uv in ob.items():
        R,c=J.world(p,*C[n]); 
        from curl0 import basis
        cam=cams[n]; B=basis(cam[3],cam[4],cam[6]); f=full(cam); d=np.array([(uv[0]-320)/f,(uv[1]-180)/f,1])@B; d/=np.linalg.norm(d); M=np.eye(3)-np.outer(d,d); A.append(M); b.append(M@np.array(cam[:3]))
    X=np.linalg.solve(sum(A),sum(b)); return X,[round(float(np.linalg.norm(project(X[None],cams[n])[0]-uv)),1) for n,uv in ob.items()]
if __name__=='__main__':
    for n in cams: print(n,np.round(cams[n],2))
    P=[tri({n:CAP[n][i] for n in CAP}) for i in range(4)]
    for i,(X,e) in enumerate(P): print('cap',i,np.round(X,2),e)
    c=[q[0] for q in P]; print('cap sides',[round(float(np.linalg.norm(c[i]-c[(i+1)%4])),2) for i in range(4)],'centre',np.round(np.mean(c,0),2))
    for i in range(2): X,e=tri({n:ARM[n][i] for n in ARM}); print('arm',i,np.round(X,2),e)
    X,e=tri(CR); print('crest',np.round(X,2),e)
    K=stations(); print('iou now',iou(K,.62))
