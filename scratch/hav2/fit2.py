import sys; sys.argv=['x']; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hav2')
from rf import *
from scipy.optimize import least_squares
c1=[-36.77710925390964, 143.95659149321816, 47.495956872855906, 208.37377107368826, 15.910231590828005, 55.5, 0.02499958260859789]
OV['tour:528']=c1; EX=-54.78; NY=123.03
E=lambda y,z:(EX,y,z); N=lambda x,z:(x,NY,z)
LV=[[E(104.5,51.78),E(110.5,51.6),E(116.5,51.42),N(-58.2,51.42),N(-64.5,51.5)],[E(104.3,57.32),E(110.1,57.23),E(116,57.15),N(-58.2,57.13),N(-70.6,57.15)],[E(104,62.68),E(110,62.65),E(116,62.58),N(-58.2,62.57),N(-74.3,62.55)],
[E(101.5,66.35),E(122.5,66.25),N(-55.5,66.38),N(-76.5,66.2)],[E(101.5,63.95),E(122.5,63.78),N(-55.5,63.86),N(-76.5,63.75)]]
px=[proj('tour:528',l)[0] for l in LV]
full=[((-55.0,122.95,68.78),(1266,192)),((-77.3,122.95,68.78),(1954,760)),((-55.0,101.04,68.78),(450,553))]; vert=[((EX,NY,55),1158),((EX,NY,49),1122),((-77.5,NY,66.8),1957)]
P=np.array([p[0] for p in full]); U=np.array([p[1] for p in full],float)
for fov in (0,1):
    def cc(a): c=list(c1); c[:5]=a[:5]; c[6]=a[5]; c[5]=a[6] if fov else c1[5]; return c
    def res(a):
        c=cc(a); uv,_=v.project(P,c); r=list(((uv-U)/3).ravel())
        for p,u in vert: r.append((v.project(np.array([p]),c)[0][0][0]-u)/3)
        for k,l in enumerate(LV):
            Q=np.array(l); Q[:,2]=a[7+k]; uv,_=v.project(Q,c); r+=list((uv[:,1]-px[k][:,1])/2)
        return np.array(r)
    s=least_squares(res,[*c1[:5],c1[6],c1[5],51.6,57.2,62.6,66.3,63.9],loss='soft_l1'); r=res(s.x); print('cam',[round(float(x),3) for x in cc(s.x)],'levels',s.x[7:].round(2)); print('pts',(r[:6]*3).round(0),'vert',(r[6:9]*3).round(0),'lv',(r[9:]*2).round(1)); print([float(x) for x in cc(s.x)])
