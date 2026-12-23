import sys,numpy as np,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; F.lens('tour'); F.size(3840,2160)
from scipy.optimize import least_squares
m=86.415; pj=json.load(open(S+'refvid/tour.poses.json'))
obs=[('936','A',936,1037),('936','B',746,995),('936','C',986,193),('936','D',817,12),('936','E',995,58),('936','F',1295,1217),('936','G',1103,1204),('936','g',1068,1201),('936','H',1348,1302),
('938','G',80,1200),('938','g',8,1195),('938','F',605,1240),('938','H',692,1382),
('926','F',218,2072),('926','G',122,2065),('926','g',85,2063),('926','A',50,1952),('926','C',256,1347),('926','E',288,1255),('926','T',330,1132)]
fr=['936','938','926']; p0=np.concatenate([np.array(pj[f])[[0,1,2,3,4,6]] for f in fr]); q0=np.array([.2,47.30,49.93,50.41,51.05,2.735,1.745,3.74,-12.92])
sp=np.tile([.25,.25,.12,.5,.5,.5],3); sq=np.array([1,1,1,1,1,.06,.06,.06,.0001])
def world(n,q):
    D,zA,zC,zE,zT,xa,xb,R,Y=q
    return {'A':(m+xa,Y+D,zA),'B':(m+xb,Y+D,zA),'C':(m+xa,Y+D,zC),'D':(m+xb,Y+D,zC),'E':(m+xa,Y+D,zE),'T':(m+xa,Y+D,zT),'F':(92.37,Y,46.83),'G':(m+R,Y,46.83),'g':(m+R,Y+D,46.83),'H':(92.52,Y-.15,46.42)}[n]
def cam(p): return [p[0],p[1],p[2],p[3],p[4],55.5,p[5]]
def proj(x):
    q=x[18:]; out=[]
    for f,n,u,w in obs: k=fr.index(f); r,_=v.project(np.array([world(n,q)]),cam(x[k*6:k*6+6])); out.append((r[0,0]-u,r[0,1]-w))
    return np.array(out)
def res(x): return np.concatenate([(proj(x)/4).ravel(),(x[:18]-p0)/sp,(x[18:]-q0)/sq])
s=least_squares(res,np.concatenate([p0,q0]),loss='soft_l1',x_scale=np.concatenate([sp,sq]))
print('cost',s.cost); 
for k,f in enumerate(fr): print(f,s.x[k*6:k*6+6].round(3),'shift',(s.x-np.concatenate([p0,q0]))[k*6:k*6+6].round(2))
print('D zA zC zE zT xa xb R Y',s.x[18:].round(3)); 
for o,r in zip(obs,proj(s.x)): print(o[0],o[1],r.round(0))
if len(sys.argv)>1:
    j=json.load(open(S+'chapel4k/poses.json'))
    for k,f in enumerate(fr): j['tour:'+f]=cam(list(map(float,s.x[k*6:k*6+6])))
    json.dump(j,open(S+'chapel4k/poses.json','w'))
