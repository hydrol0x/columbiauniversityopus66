from ba import *
import io,contextlib,itertools,ba
orig={f:[t[0] for t in O[f][1]] for f in O}
def one(f,sh,pri=.8):
    # single frame, NX4-8 fixed at best guess, others fixed
    N=[-113.6,-109.3,-105.0,-100.8,-96.0,-91.7,-86.6,-81.3,-76.8,-72.0,-67.7,-63.4,-59.1]
    ks=[k+sh for k in orig[f]]
    if max(ks)>12: return None
    a=O[f][1]
    def res(c):
        r=[]
        for k,(k0,ue,uw,h,s) in zip(ks,a):
            for uu,X,e in ((ue,N[k]+hn,0),(uw,N[k]-hn,1)):
                if uu is None: continue
                A=proj(c,[X,Y,ZT]); B=proj(c,[X,Y,ZB]); m=A+(B-A)*.6
                r.append((m[0]-uu)*.5)
                if h[e] is not None: r.append(A[1]-h[e])
                if s[e] is not None: r.append(B[1]-s[e])
        r+=[(c[1]+105.8)/.3,(c[2]-42.1)/.15,c[5]/.5]
        return np.array(r)
    best=None
    for x in range(-114,-70,4):
        for yaw in (-15,0,10):
            s=least_squares(res,[x,-105.6,42.1,yaw,3,0],loss='soft_l1')
            if best is None or s.cost<best.cost: best=s
    return best
for f in (44,50,52,54):
    for sh in (-2,-1,0,1,2,3):
        if min(orig[f])+sh<0: continue
        b=one(f,sh)
        if b is not None: print(f,sh,[k+sh for k in orig[f]],'cost %.1f'%b.cost,b.x.round(2))
