import sys; sys.argv=['x']
exec(open('/tmp/claude-0/s/948675706019/scratchpad/broadway/poses.py').read().split("if __name__")[0])
q=lambda x,y:(x/3,200+y/3)
near=[q(290,400),q(145,355),q(5,325)]; far=[q(780,168),q(680,160),q(590,148),q(500,142),q(418,133),q(345,128),q(275,122)]
L=dict(kerb=[q(600,330),q(790,200)],l1=[q(585,148),q(720,95)],med=[q(0,68),q(350,33)])
def line(c,x,pts,ys):
    K=proj(c,[g(x,y) for y in ys]); B=np.polyfit(K[:,1],K[:,0],2); return np.array([(np.polyval(B,w)-u)*.5 for u,w in pts])
def res(p,full=False):
    c=p[:6]; s,a,yf,yn,x1=p[6:]; X=[g(-a-k*s,yn) for k in range(3)]+[g(-a-k*s,yf) for k in range(7)]; r=proj(c,X)-np.array(near+far)
    k=[line(c,-125.2,L['kerb'],(-2,0,2,4,8)),line(c,x1,L['l1'],(3,5,8,12)),line(c,-137.4,L['med'],(3,6,10,15,20))]
    G=H(c[0],c[1]); e=np.r_[r.ravel(),*k,c[5]*.5,(c[2]-G-2.05)*8,(yn+.9)*1,(yf-3.7)*1]; return (e,r,k) if full else e
r=least_squares(res,[-122.5,-6,43.2,115,2,0,1.,125.7,3.7,-.9,-128],loss='soft_l1',f_scale=2.); print(np.round(r.x,2)); e,a,b=res(r.x,True); print(np.round(a,1).tolist(),[np.round(t,1).tolist() for t in b])
P['2268']=[*map(float,r.x[:5]),v.FOV,float(r.x[5])]; json.dump(P,open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad2a2e1538358379f/poses_mine.json','w'),indent=0)
z=lambda x,y:(x/5,195+y/5)
def gd(s,p,dz=0):
    a=ground((s,*p),41.4+dz)
    for _ in range(4): a=ground((s,*p),H(a[0],a[1])+dz)
    return a.tolist()
for n,p in dict(l1a=(935,268),l1b=(1205,183),l2a=(0,193),l2b=(505,130),l3a=(960,75),l3b=(1110,60),l4a=(1350,30),l4b=(1390,22),kerbmed=(100,135),kerbmed2=(700,60),kerbE1=(1000,545),kerbE2=(1270,390),bin_=(805,1130/1),wallend=(275,110)).items(): print(n,gd(2268,z(*p)))
from g import hgt
print('basket', hgt(2268,z(805,1000),z(790,375),41.6))
