import sys; sys.path.insert(0,'.')
from pnp import *
Y=-120.92; hn=.665; NXx=[-113.6,-109.3,-105.0,-100.8,-95.95,-91.15,-86.4,-81.65,-76.85]; ZB,ZT=42.95,45.55
def W(k,e,w,top,bot):   # window k: u of the e / w edges, (v at e, v at w) for head and sill
    r=[]; x=NXx[k]
    for uu,X,i in ((e,x+hn,0),(w,x-hn,1)):
        if uu is None: continue
        for vv,Z,n in ((top,ZT,'T'),(bot,ZB,'B')):
            if vv and vv[i] is not None: r.append(('w%d%s%s'%(k,'EW'[i],n),(uu,vv[i]),[X,Y,Z]))
            elif n=='B' and not (top and top[i] is not None): r.append(('w%d%s'%(k,'EW'[i]),(uu,None),[X,Y,44.]))
    return r
P={}
P[2156]=W(3,51.5,103,None,(None,None))+W(2,154,168,(66,88),(176,180))+W(1,187,194,(114,126),(183,188))+W(0,203,208.5,(138,144),(191,195))+[('corner',(215,None),[-117.73,Y,44.])]
P[2154]=W(3,73,97,(27,55),None)+W(2,124.5,136,(95,112),(186,182))+W(1,148.5,154.5,(127,138),None)+W(0,161.5,166.5,(144,150),(196,195))
g=[-117.73]
def go(s,near,yaw,x0):
    un=None; return solve(P[s],[x0,-117.6,42.0,yaw,2,0])
if __name__=='__main__':
    go(2156,3,165,-96); go(2154,3,165,-93)
    for near in (0,1,2):
        P[2162]=W(near,558.5,603,(45,5),(None,None))+W(near+1,491,505,(112,99),(194,192))+W(near+2,457.5,465,(144,138),None)+W(near+3,440.5,445,(158,156),None)+W(near+4,430,433,(171,168),None)
        # looking east: the nearer edge is the west one
        q=[]
        for n,uv,p in P[2162]: q.append((n,uv,p))
        print('near',near); solve(q,[NXx[near]-5,-117.6,42.0,10,2,0])
