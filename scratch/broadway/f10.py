import sys; sys.argv=['x']
exec(open('/tmp/claude-0/s/948675706019/scratchpad/broadway/poses.py').read().split("if __name__")[0])
far=[z1(458,756),z1(535,752),z1(598,747),z1(660,742),z1(718,740),z1(772,736)]; near=[z1(495,806),z1(582,798),z1(668,790),z1(748,786),z1(826,780),z1(900,772)]
stop=[z1(425,733),z1(700,717),z1(970,706)]
# buildings: Pulitzer NW corner x=-118.9,y=-120.9 vertical edge?  kerb line x=-125.6
def res(q,full=False):
    c=q[:6]; s,a,yf,yn,ys=q[6:]; X=[g(-a-k*s,yf) for k in range(6)]+[g(-a-k*s,yn) for k in range(6)]; r=proj(c,X)-np.array(far+near)
    S=proj(c,[g(x,ys) for x in (-126.,-128.5,-131,-134,-137.4)]); # stop line as a line: distance of pixels to polyline fit
    A=np.polyfit(S[:,0],S[:,1],1); t=np.array([np.polyval(A,u)-w for u,w in stop])
    K=proj(c,[g(-125.6,y,.0) for y in (-110,-112,-114,-116,-118)]); kp=[z1(436,866),z1(418,775)]; B=np.polyfit(K[:,1],K[:,0],1); kk=np.array([np.polyval(B,w)-u for u,w in kp])
    e=np.r_[r.ravel(),t*2,kk, c[5]*.5,(s-.9)*5,(a-126.0)*3,(yf+118.4)*2,(yn+113.4)*2,(ys+121.5)*3]; return (e,r,t,kk) if full else e
r=least_squares(res,[-124.8,-103,41.2,-112,4,0,.9,126.1,-118.4,-113.4,-121.5],loss='soft_l1',f_scale=2.); print(np.round(r.x,2)); e,a,b,c=res(r.x,True); print(np.round(a,1).tolist(),np.round(b,1),np.round(c,1))
P['10']=[*map(float,r.x[:5]),v.FOV,float(r.x[5])]; json.dump(P,open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad2a2e1538358379f/poses_mine.json','w'),indent=0)
