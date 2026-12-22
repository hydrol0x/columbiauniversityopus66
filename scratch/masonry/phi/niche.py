import sys,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa82c58ea578d56d0/tools')
import video_match as v; v.W,v.H=3840,2160
P=json.load(open(S+'refvid/tour.poses.json')); v.FOV,v.K1,v.K2=json.load(open(S+'refvid/lens.json')).get('tour',[55.5,-.08,.01]) if True else 0
def ray(k,uv):
    c=P[k]; a=v.unproject(np.array([uv],float),np.ones(1),c)[0]; C=np.array(c[:3]); return C,a-C
def at(k,uv,d): C,D=ray(k,uv); t=(117.65-d-C[0])/D[0]; q=C+D*t; return round(q[1]+39.725,3),round(q[2],3)
A=lambda x,y:('1006',(1.630*x,555+1.630*y)); B=lambda x,y:('1190',(320+x*.9936/2,880+y*.9936/2))
F={'outer R':(A(470,430),B(912,500)),'roundel':(A(420,430),B(862,515)),'casing R':(A(262,500),B(690,600)),'casing L':(A(17,500),B(512,600)),'casing top':(A(165,280),B(600,350)),'side win L':(A(300,455),B(733,550)),'side win R':(A(350,455),B(773,550)),'block top':(A(333,405),B(752,480)),'disc':(A(488,193),B(907,165)),'key':(A(262,90),B(710,100)),'rail':(A(130,548),B(600,690))}
for n,(a,b) in F.items():
    # depth where both views agree in u
    best=min((abs(at(*a,d)[0]-at(*b,d)[0]),d) for d in np.arange(-1,3,.01)); d=best[1]; print(f'{n:11} d {d:5.2f}  1006 {at(*a,d)} 1190 {at(*b,d)}   at d0: {at(*a,0)} {at(*b,0)}')
print('--')
for n,p,d in [('key top',A(265,35),-.35),('key capL',A(208,72),-.35),('key capR',A(312,75),-.35),('key bottom',A(255,172),-.12),('pil L edge',A(520,430),-.12),('sill band bottom',A(400,85),-.04),('arch inner top',A(170,155),.0),('imp band bottom',A(500,462),0),('imp top',A(500,425),0)]: print(n,at(*p,d))
