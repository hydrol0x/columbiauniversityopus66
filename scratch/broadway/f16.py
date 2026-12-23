import sys; sys.argv=['x']
exec(open('/tmp/claude-0/s/948675706019/scratchpad/broadway/poses.py').read().split("if __name__")[0])
from g import hgt
z2=lambda x,y:(x/3,60+y/3)
near=[z3(440,1070),z3(305,1055),z3(180,1043),z3(60,1028)]; far=[z3(505,988),z3(400,977),z3(297,970),z3(215,963),z3(135,957)]
kerb=[z3(585,1190),z3(610,1000),z3(622,900)]
def line(c,x,pts,ys):
    K=proj(c,[g(x,y) for y in ys]); B=np.polyfit(K[:,1],K[:,0],2); return np.array([(np.polyval(B,w)-u)*.5 for u,w in pts])
# survey corners seen: Barnard Reid/Hewitt block SE corner etc. come from the buildings file
def res(p,full=False):
    c=p[:6]; s,a,yf,yn=p[6:]; X=[g(-a-k*s,yn) for k in range(4)]+[g(-a-k*s,yf) for k in range(5)]; r=proj(c,X)-np.array(near+far); k=line(c,-125.55,kerb,(-101,-98,-95,-91,-86,-80)); G=H(c[0],c[1])
    e=np.r_[r.ravel(),k,c[5]*.3,(c[2]-G-2.05)*8,(yn+95.5)*2,(yf+89.3)*2,(s-.95)*8]; return (e,r,k) if full else e
r=least_squares(res,[-124.8,-104,41.6,126,8,0,.95,126.2,-89.3,-95.5],loss='soft_l1',f_scale=2.); print(np.round(r.x,2)); e,a,b=res(r.x,True); print(np.round(a,1).tolist(),np.round(b,1).tolist())
P['16']=[*map(float,r.x[:5]),v.FOV,float(r.x[5])]; json.dump(P,open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad2a2e1538358379f/poses_mine.json','w'),indent=0)
def gd(s,p,dz=.15):
    a=ground((s,*p),39.6+dz)
    for _ in range(4): a=ground((s,*p),H(a[0],a[1])+dz)
    return a
b=gd(16,z3(738,1108)); print('basket',b,hgt(16,z3(738,1108),z3(738,945),b[2]))
print('wall S/N ends', [np.round(gd(16,z2(*q),0),2).tolist() for q in ((430,628),(730,635),(915,615),(825,622))], 'tops', [hgt(16,z2(*q),z2(*t),gd(16,z2(*q),0)[2])[1] for q,t in (((432,632),(436,598)),((728,636),(712,598)))])
