import ba2, json
ba2.V.K1=0.; ba2.V.project.__defaults__  # undistorted picks
Pj=ba2.V.project
ba2.V.project=lambda P,c,k=0.: Pj(P,c,0.)
from ba2 import solve,report
Po=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2/poses_mine.json'))
Y=-120.92; h='.665'
E=lambda b: f'{b}+{h}'; W=lambda b: f'{b}-{h}'      # seen from the north: east edge on the left
def win(b,L=None,R=None):      # L,R: (utop,vtop,ubot,vbot) or partial
    r=[]
    for side,e in ((L,E(b)),(R,W(b))):
        if side:
            ut,vt,ub,vb=side
            if ut is not None: r.append((ut,vt if vt else 0,e,Y,'T','uv' if vt else 'u'))
            if ub is not None: r.append((ub,vb if vb else 0,e,Y,'B','uv' if vb else 'u'))
    return r
pk={'40':win('b4',(254,127.3,253,182.5),(280,126.5,279.5,179.5))+win('b2',(438.5,118.5,440,181.5),(474.5,117,475.5,181.5))+win('b1',(549,114,551.5,179))+win('b3',None,(369.7,None,369.2,None))+win('b5',(168,None,166.5,183),(190.5,131,189.5,183))+win('b6',(102.5,136.5,99.5,183),None)+win('b7',None,(59,None,56.5,None))+win('b8',None,(5,None,4,None)),
 '42':win('b4',(539.5,115,541,183),(580,109.5,582,181))+win('b5',(431,132,431.5,187),(457.5,129,457.5,186))+win('b6',None,(382,143,381.5,187))+win('b7',(316,154,316,191.5),(328.3,151.5,328,191))+win('b8',(280.5,160.5,280,192.5),(289.5,158,289.5,192)),
 '38':win('b4',(195.5,130.5,194,183.5),(221,128.5,219,181))+win('b3',(276.5,127,276,183),(304.5,125.5,303.5,182.5))+win('b2',(367.5,122,368,182),(399.7,121,399.7,182))+win('b5',(115,134.5,112,183.5))+win('b6',None,(71,137,67.5,183))+win('b7',None,(10,140,5.5,None))}
cams={s:Po[s] for s in pk}
un=dict(b1=-113.6,b2=-109.3,b3=-105.,b4=-100.8,b5=-96.,b6=-91.3,b7=-86.7,b8=-82.,T=45.55,B=42.95)
pr={'b1':(-113.6,8),'b2':(-109.3,8),'b3':(-105,8),'b4':(-100.8,8),'T':(45.55,12),'B':(42.95,12)}
for s in cams: pr[s]={2:(cams[s][2],3)}
C,U,T=solve(cams,pk,un,pr); report(C,U,T,1.6)
json.dump({s:[round(float(v),3) for v in c] for s,c in C.items()},open('my4.json','w'))
