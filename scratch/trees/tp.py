"""tpose(sec, [(u,v,(x,y,z))...], guess): pose of a raw frame from marked world points (raw pixels)"""
from geo import *
from scipy.optimize import least_squares
def tpose(s,L,c0,h=1.6,sh=.1):
    f=und(np.array([a[:2] for a in L],float)); P=np.array([a[2] for a in L],float); w=np.array([a[3] if len(a)>3 else 1. for a in L])
    def res(q,full=False):
        R=v.basis(q[2],q[3],q[4]); C=np.array([q[0],q[1],gz(q[0],q[1])+q[5]]); p=(P-C)@R.T; xy=p[:,:2]/np.maximum(p[:,2:],.2); r=(xy-f)*F
        return r if full else np.r_[(r*w[:,None]).ravel(),(q[5]-h)/sh,q[4]/1.5]
    o=least_squares(res,[*c0,h],loss='soft_l1',f_scale=3); q=o.x; PS[float(s)]=(np.array([q[0],q[1],gz(q[0],q[1])+q[5]]),v.basis(q[2],q[3],q[4]),'tp'); print(s,'x y yaw pitch roll h',q.round(2)); print(np.c_[np.array([a[:2] for a in L]),res(q,True).round(1),P.round(1)]); return q
