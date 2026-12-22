from ortho import *
k=2.25; Q=(60,-5.92),(70,-5.92)
def P(s,pts): print(s,[tuple(onplane(C[str(s)],u/k,v/k,*Q)[:2]) for u,v in pts])
print('leaf TL TR(near) , window corners, hood tips')
P(896,[(800,443),(855,436),(805,283),(838,281),(812,342),(843,336)]); P(900,[(1190,703),(1262,680),(1150,490),(1185,460),(1178,565),(1210,548)])
print('frame outer top'); P(896,[(783,422),(872,408)]); P(900,[(1150,660),(1270,612)])
# hood: plane shifted to proj .36
Q=(60,-5.62),(70,-5.62); print('hood top edge, plane -5.62'); P(896,[(770,372),(880,350)]); P(900,[(1118,610),(1270,550)])
# great cornice tips
import scipy.optimize as so
def res(p):
    x,hw,z=p; r=[]
    for s,y,(u,v) in ((896,YC-hw,(612,170)),(900,YC+hw,(476,388)),):
        q,_=proj([(x,y,z)],C[str(s)]); r+=list(q[0]-np.array([u/k,v/k]))
    return r
YC=-.30
r=so.least_squares(res,[69.6,2.6,53.6]); print('cornice top tip x,hw,z',r.x,r.fun)
def res2(p,a,b):
    x,hw,z=p; r=[]
    for s,y,(u,v) in ((896,YC-hw,a),(900,YC+hw,b)): q,_=proj([(x,y,z)],C[str(s)]); r+=list(q[0]-np.array([u/k,v/k]))
    return r
for n,a,b in (('cornice bottom/neck',(565,205),(490,432)),('frame outer top corner',(553,205),(495,440)),('opening corner',(495,270),(552,532))): r=so.least_squares(res2,[69.9,2.2,53.],args=(a,b)); print(n,r.x.round(3),r.fun.round(1))
im=np.hstack([zoom(896,150,30,290,150,6,cam=C['896']),zoom(900,200,160,340,280,6,cam=C['900'])]); cv2.imwrite('w13.jpg',im); im=np.hstack([zoom(896,335,115,405,285,7,cam=C['896']),zoom(900,480,190,590,360,7,cam=C['900'])]); cv2.imwrite('w14.jpg',im)
