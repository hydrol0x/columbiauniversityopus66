import sys,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F, numpy as np
f,s=F.view('drone2:476'); F.size(3840,2160); c=F.cam(f,s)
def pl(p,x): return 67.6+.525*(x-100.59) if p=='c' else 67.6+.5025*(x-101.15)
def sol(u,p,off=(19,-24)):
    u=np.array(u,float)+off; A=np.array([104.,35.]); g=lambda A:F.v.project(np.array([[A[0],A[1],pl(p,A[0])]]),c)[0][0]-u
    for _ in range(20):
        r=g(A); J=np.stack([(g(A+d)-r)/1e-3 for d in np.eye(2)*1e-3],1); A=A-np.linalg.solve(J,r)
    return A
for n,u,p in [('pipe1',(564,1422),'c'),('pipe2',(707,1791),'c'),('pipe3',(414,2145),'c'),('vent',(368,1973),'c'),('ventS',(509,1823),'c'),('ventup',(213,1909),'c'),('brown0',(165,1640),'c'),('brown1',(400,1700),'c'),('yel',(640,1790),'c'),('strip0',(1009,1410),'c'),('strip1',(310,1420),'c'),('eave d6',(841,1691),'c'),('chim',(428,1216),'w'),('apex',(347,1184),'w'),('greenW',(600,1330),'w'),('eaveband',(733+0,1700),'c')]: print(n,np.round(sol(u,p),2),np.round(sol(u,p,(0,0)),2))
