import numpy as np,math
from scipy.optimize import least_squares
from phcal import B
XW=-118.38; h=.57
def pj(p,X):
    q=(np.asarray(X)-p[:3])@B(p[3],p[4],p[5]).T; r=q[...,:2]/q[...,2:]; r2=(r**2).sum(-1,keepdims=True); return r*(1+p[7]*r2)*p[6]+[512,341.5]
def run(ya,yb,c0=39.71,dc=.703):
    C=[c0+k*dc for k in range(8)]  # 39.71 40.41 41.12 41.82 42.52 43.23 43.93
    P=[(ya-h,C[2],967.3,113.3),(ya+h,C[4],914,23.3),(ya+h,C[2],911.7,136.7),(yb-h,C[4],842.3,76.7),(yb-h,C[2],842.3,166.7),(yb+h,C[4],816,95),(yb+h,C[2],816,176.7),(ya+h,C[0],915,247.3),(yb+h,C[0],811.7,258.3)]
    L=[(780,C[k],v) for k,v in ((0,261),(1,226),(2,190.7),(3,155),(4,120.7),(5,85.7),(6,49.3))]   # points on course lines at column u
    def res(p,full=False):
        r=[]
        for y,z,u,v in P: q=pj(p,[XW,y,z]); r+=[q[0]-u,q[1]-v]
        for u,z,v in L:
            a=pj(p,[XW,-144.6,z]); b=pj(p,[XW,-143,z]); t=(u-a[0])/(b[0]-a[0]); r+=[a[1]+t*(b[1]-a[1])-v]
        return np.r_[r,p[7]*20]
    best=None
    for x in (-119.6,-120.4,-121.5):
        for dy in (4,7,11):
            for f in (700,1000,1400):
                for yaw in (90,100):
                    try: q=least_squares(res,[x,ya-dy,40.2,math.radians(yaw),0.,0,f,0],loss='soft_l1',f_scale=1.5,x_scale=[.3,1,.3,.05,.05,.05,100,.1])
                    except Exception: continue
                    if best is None or q.cost<best.cost: best=q
    return best,res
if __name__=='__main__':
    for ya,yb in ((-149.81,-146.93),(-151.69,-149.81),(-154.57,-151.69)):
        b,res=run(ya,yb); p=b.x; print('cam',ya,yb,'cost',round(b.cost,2),p[:3].round(2),np.degrees(p[3:6]).round(1),p[6].round(),p[7].round(3)); print('  ',res(p).round(1).tolist())
        def W(u,v,X=XW): return least_squares(lambda t:pj(p,[X,t[0],t[1]])-[u,v],[-141,42]).x.round(2)
        for n,u,v in (('A1 outer R',780.7,181),('A1 outer L',747,178),('A1 open R sill',773.6,200),('A1 open L sill',751.4,205.7),('A1 crown out',765.7,-1),('A1 crown in',765,15.7),('A2 outer L',710.7,143),('A2 outer R',734.3,140),('A2 in L',716.4,143),('A2 in R',731.1,140),('A2 crown out',724.3,53.6),('A2 crown in',725.4,70),('A2 sill L',717,222.9),('A2 sill R',730,217.9),('A2 base L',710.7,243.6),('A2 base R',733.6,237.9),('A3 outer L',685.7,150),('A3 outer R',703.6,150),('A3 crown out',696.4,92.6),('A3 crown in',696.9,105),('A3 in L',690.3,150),('A3 in R',701.7,150),('A3 sill L',692.9,232.1),('A3 sill R',701.7,228.6),('bw1 L',749.3,265),('bw1 R',763.6,263.6),('door L',690.3,270.7),('door R',696,270),('Pul F1 R top',677.1,197.9),('Pul F1 R bot',677.1,235)): print('   ',n,W(u,v))
