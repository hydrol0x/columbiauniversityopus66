import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/lewisohn')
from cam import *
from scipy.optimize import least_squares
C=np.array((-86.53,.47)); T=Terr(); n=float('nan')
def tan(c,side,r,z):
    d=C-np.array(c[:2]); D=np.hypot(*d); a=math.atan2(d[1],d[0])+side*math.asin(r/D); L=math.sqrt(D*D-r*r); return project([(c[0]+L*math.cos(a),c[1]+L*math.sin(a),z)],c)[0]
def fit(P,tg,c0,z0,sp=3.,sz=.25):
    P=np.array(P,float); c0=np.array(c0,float)
    def full(x): return [x[0],x[1],x[2],x[3],x[4],55.5,x[5]]
    def f(x,raw=False):
        c=full(x); r=project(P[:,:3],c)-P[:,3:5]; r=np.where(np.isnan(r),0,r); w=P[:,5:6] if P.shape[1]>5 else 1
        t=[tan(c,s,rr,z)[0]-u for s,rr,z,u in tg]
        if raw: return np.round(r,1).tolist(),np.round(t,1)
        return np.concatenate([(r*w).ravel(),np.array(t),[(x[0]-c0[0])/sp,(x[1]-c0[1])/sp,(x[2]-z0)/sz,x[5]/3.]])
    s=least_squares(f,[c0[0],c0[1],z0,c0[2],c0[3],0],loss='soft_l1',f_scale=2.,x_scale=[3,3,.3,5,5,2]); c=full(s.x); print(np.round(c,2).tolist(),'cost %.1f'%s.cost,f(s.x,True)); return c
if __name__=='__main__':
    a=fit([(*C,79.5,154,131.5,1),(-66.18,.3,63.2,28,174,.5),(-99.65,7.32,60.6,212.5,229,1),(-86.5,9.4,63,171.5,n,.7)],[(1,8.39,68.8,99.5),(-1,8.39,68.8,190)],(-46,68,-130,5),47.95)
    b=fit([(*C,79.5,301.5,144,1),(-66.18,.3,63.2,208.5,194,.6),(-66.18,-5.55,60.8,196,212,.5),(-86.5,9.4,63,323.5,n,.7)],[(1,8.39,68.8,262)],(-46,68,-128,5),47.95)
    d=fit([(*C,79.5,343,12,1),(-99.65,7.0,60.6,236.5,91.5,1),(-99.65,.4,63.2,369,45,.0),(-99.07,-5.92,53.6,364.5,152,.5),(-99.07,6.72,58.57,237.5,118.5,.5),(-99.8,17.4,67,168,64,.8),(-99.65,-6.2,60.6,350,65.5,.0)],[(1,8.39,68.8,291)],(-123,-12,23,18),42.15,2.5)
