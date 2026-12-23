import sys; sys.path.insert(0,'.'); from rays import *
from scipy.optimize import least_squares
X=99.7
A={ # name: (850 px x4, 852 px x3), names in terms of the mirror
'oval':((855,440),(612,222)),
'lintel near':((1060,662),(357,376)),
'gwin bottom near':((1168,1030),(208,706)),
'w1 top near':((650,418),(820,232)),'w1 bottom far':((590,640),(865,412)),
'w0 top near':((468,480),(978,300)),'w0 bottom far':((425,672),(1005,455)),
'masc bottom near mid':((925,318),(556,92)),'masc other bottom':((797,343),(684,140)),
'door top near mid':((895,822),(520,530)),'door top far':((778,832),(650,542)),
'upper w1 top':((685,105),(826,2)),'upper w1 bot':((625,282),(866,135)),
'upper w0 top':((505,185),(975,78)),'upper w0 bot':((460,355),(1005,212)),
}
P3=[];Q=[]
for n,(a,b) in A.items():
    p=atx((850,a[0]/4,a[1]/4),X); P3.append([p[0],80.6-p[1],p[2]]); Q.append([b[0]/3,b[1]/3])
P3=np.array(P3);Q=np.array(Q)
def res(c):
    cam=[c[0],c[1],c[2],c[3],c[4],55.5,c[5]]; uv,z=v.project(P3,cam); return np.concatenate([(uv-Q).ravel(),[c[5]*1.5,(c[2]-48.5)*4]])
best=min((least_squares(res,[88.5,y0,48.5,yaw,11,0],loss='soft_l1') for y0 in (37,39,41) for yaw in (-40,-52)),key=lambda r:r.cost)
print(best.x,best.cost); print(np.round(res(best.x)[:-2].reshape(-1,2),1))
json.dump([round(float(t),3) for t in list(best.x[:5])+[55.5,best.x[5]]],open('cam852.json','w'))
