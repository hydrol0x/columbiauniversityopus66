from ray import *
from scipy.optimize import least_squares
N=lambda t,z,y=-72.29:(86.4+t,y,z)
PT={}
PT['1212']=[(N(7.69,47.5),69.5,204),(N(7.05,47.5,-71.83),94,204),(N(7.02,47.5),83.5,204),(N(7.02,47.5,-71.32),105.5,204),(N(8.70,47.5),48,205)]+[(N(7.09,48.24+.52*k,-71.83),q,w) for k,q,w in [(0,94,185),(2,94,155),(4,95.5,126),(6,97,97),(8,99,68.5),(10,100,40.5)]]+[(N(7.09,54.5,-71.83),101,12.5)]
# column silhouettes: tangent points handled as vertical lines at z 50
COL={'1212':[(6.54,156.5,150),(6.54,192.5,150),(2.18,212,150),(-2.18,223.5,150),(-6.54,231.5,150)],'1208':[(6.54,206.5,170),(6.54,229.5,170),(2.18,238.5,170),(-2.18,246,170)]}
PT['1208']=[(N(15.35,47.5,-72.1),52.5,242.5),(N(7.69,47.5),148.5,232),(N(7.05,47.5,-71.83),161.5,230.5),(N(7.02,54.5,-72.29),157.5,99.5),(N(7.02,54.97,-72.29),157.5,93.5)]+[(N(7.09,48.24+.52*k,-71.83),q,w) for k,q,w in [(0,162,218),(3,162.5,187.5),(6,164,158),(9,166,128)]]
def cam(q): return [q[0],q[1],q[2],q[3],q[4],v.FOV,q[5]]
def solve(s,q0,pz=None):
    X=np.array([a for a,_,_ in PT[s]]); uv=np.array([(a,b) for _,a,b in PT[s]],float)
    def res(q):
        p,_=v.project(X,cam(q),0); r=[(p-uv).ravel()]
        for t,u,w in COL.get(s,[]):
            c=np.array([86.4+t,-69.45]); d=c-q[:2]; n=np.linalg.norm(d); a=np.arcsin(.585/n); e=[]
            for sg in (-1,1):
                th=np.arctan2(d[1],d[0])+sg*a; T=q[:2]+np.array([np.cos(th),np.sin(th)])*n*np.cos(a); p1,_=v.project(np.array([[T[0],T[1],50.+(170-w)*.02]]),cam(q),0); e.append(p1[0][0]-u)
            r.append([min(e,key=abs)])
        r.append([q[5]*.5]); 
        return np.concatenate(r)
    r=least_squares(res,q0,loss='soft_l1'); e=res(r.x); print(s,np.round(r.x,3),'rms %.2f'%np.sqrt((e**2).mean()),np.round(e,1)); P[s]=cam(list(r.x))
if __name__=='__main__':
    solve('1212',[104,-65,47.6,175,5,0]); solve('1208',[110,-65.5,47.8,176,5,0])
    def tri(o):
        A=[];b=[]
        R=[]
        for s,u,w in o:
            p=onu(s,u,w,0,80); c=np.array(P[s][:3]); d=p-c; d/=np.linalg.norm(d); M=np.eye(3)-np.outer(d,d); A.append(M); b.append(M@c); R.append((c,d))
        X=np.linalg.lstsq(np.concatenate(A),np.concatenate(b),rcond=None)[0]; return np.round(X,2),[round(float(np.linalg.norm(np.cross(X-c,d))),3) for c,d in R]
    T=dict(rampOutR=[('1204',296,276),('1208',251,277.5),('1212',211,289)],rampOutL=[('1204',288,276),('1208',241,277.5),('1212',186,289)],rampInR=[('1204',258,276),('1208',195,278),('1212',94,289)],rampInL=[('1204',250,276),('1208',182,278),('1212',68,289)],
     post=[('1204',304,251),('1208',268,252),('1212',252,237)],line2=[('1204',345,255.5),('1208',300,256.5),('1212',300,242)],railE=[('1204',246,272),('1208',180,272),('1212',73,275)],railW=[('1204',196,272),('1208',116,272)],inTop=[('1208',228,240),('1212',186,222)],box=[('1204',276,232),])
    for k,o in T.items():
        if len(o)>1: print(k,*tri(o))
