import numpy as np
p=np.load('pts.npy'); x,y,z=p[:,0],p[:,1],p[:,2]
def cells(m,u,edges,t):
    print(t,'counts on the S line (floor) / on the W line (S+2.5) / rest, per bay'); print('       ',' '.join('%5.1f-%5.1f '%(a,b) for a,b in zip(edges[:-1],edges[1:])))
    for k in range(9,-2,-1):
        S=56.4+5.70*(k-1)+.05*0; r=[]
        for a,b in zip(edges[:-1],edges[1:]):
            lo,hi=min(a,b)+.3,max(a,b)-.3; q=m&(u>lo)&(u<hi); s=(q&(abs(z-S)<.3)).sum(); w=(q&(abs(z-S-2.5)<.3)).sum(); rr=(q&(z>S-2.9)&(z<S+2.2)&(abs(z-S)>.35)).sum(); r.append('%4d%4d%4d'%(s,w,rr))
        print('S %.1f  '%S,' '.join(r))
W=[199,192.2,185.8,179.6,173.3,166.9,160.3,153.8,147.3,140.5]
cells((x<-117.2)&(x>-119),y,W,'WEST (north at left, as seen from Broadway)')
cells((x>-98.7)&(x<-96.5),y,[173.2,179.5,185.9,192.3,199],'EAST north part')
cells((y>198.2)&(y<200.3),x,[-98,-104.5,-110.9,-117.5],'NORTH (east at left, as seen from 120th)')
cells((y<140.3)&(y>138.2),x,[-117.5,-111,-105,-98],'SOUTH')
