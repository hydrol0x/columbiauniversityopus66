import sys,struct,numpy as np
def ground(path='assets/world/ground.bin'):
    d=open(path,'rb').read(); n,=struct.unpack_from('<i',d,0); p=4; G={}
    for _ in range(n):
        l=d[p]; p+=1; name=d[p:p+l].decode(); p+=l; t,=struct.unpack_from('<i',d,p); p+=4; G[name]=np.frombuffer(d,np.float32,t*9,p).reshape(t,3,3); p+=t*36
    return G
def zs(G,pts,skip=('paint','crosswalk')):
    T=np.concatenate([v for k,v in G.items() if k not in skip]); N=np.concatenate([[k]*len(v) for k,v in G.items() if k not in skip]); a,b,c=T[:,0],T[:,1],T[:,2]; A=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]); r=[]
    for x,y in pts:
        u=((b[:,0]-x)*(c[:,1]-y)-(b[:,1]-y)*(c[:,0]-x))/A; w=((c[:,0]-x)*(a[:,1]-y)-(c[:,1]-y)*(a[:,0]-x))/A; k=(u>-1e-4)&(w>-1e-4)&(u+w<1.0001)&(np.abs(A)>1e-9); z=u*a[:,2]+w*b[:,2]+(1-u-w)*c[:,2]; i=np.where(k)[0]
        r.append((z[i].max(),N[i[np.argmax(z[i])]]) if len(i) else (np.nan,'-'))
    return r
if __name__=='__main__':
    sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/upground'); from lib import *; from scipy.spatial import cKDTree
    q=np.load(S+'furnald/gnd.npy'); t=cKDTree(q[:,:2]); G=ground(); P_=[(0,-75),(-30,-85),(30,-85),(0,-56),(0,-46),(-20,-46),(25,-46),(41,-60),(41,-30),(41,-10),(41,10),(41,30),(41,50),(0,41),(-20,41),(20,41),(-41,30),(-41,0),(-41,-30),(-41,-46),(41,75),(-41,75),(-56,70),(-70,16),(60,0),(80,-15),(65,-15),(100,-30),(85,25),(75,60),(86,40),(90,70),(110,60),(65,-65),(85,-66),(105,-66),(-70,-30),(-90,15),(-90,-5),(0,-105),(-80,-105),(80,-105),(0,-150)]
    for (x,y),(z,n) in zip(P_,zs(G,P_)): i=t.query_ball_point((x,y),.6); l=np.median(q[i,2]) if i else np.nan; print('%5d %5d  ours %.2f %-10s lidar %.2f  d %+.2f'%(x,y,z,n,l,z-l))
