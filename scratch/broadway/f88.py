import sys; sys.argv=['x']
exec(open('/tmp/claude-0/s/948675706019/scratchpad/broadway/poses.py').read().split("if __name__")[0])
from g import hgt
JP='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad2a2e1538358379f/poses_mine.json'
def gd(s,p,dz=.15):
    a=ground((s,*p),39.6+dz)
    for _ in range(4): a=ground((s,*p),H(a[0],a[1])+dz)
    return a
def run(sec,c0,pts,bars=None,eye=2.05,wy=2,rw=.3,lines=()):
    """pts: ground points (x,y,dz)->pixel; bars: dict(x0=first bar x guess, dir, y=(s,n), px=[(k,'s'|'n',pix)])"""
    def res(p,full=False):
        c=p[:6]; X=[g(*q[:3]) for q,u in pts]; U=[u for q,u in pts]
        e=[]
        if bars:
            s,a,ys,yn=p[6:]; X+= [g(a+bars['dir']*k*s, ys if w=='s' else yn) for k,w,u in bars['px']]; U+=[u for k,w,u in bars['px']]; e=[(ys-bars['y'][0])*wy,(yn-bars['y'][1])*wy,(s-.97)*10,(a-bars['x0'])*2]
        for lx,dz,pp in lines:
            for u in pp:
                P['_']=[*c[:5],v.FOV,c[5]]; o,d=ray('_',*u); t=(H(-130,c[1]+8)+dz-o[2])/min(d[2],-1e-3); q=o+d*t; e=list(e)+[(q[0]-lx)*300/max(3,abs(t))]
        r=proj(c,X)-np.array(U) if X else np.zeros((1,2)); q=np.r_[r.ravel(),e,c[5]*rw,(c[2]-H(c[0],c[1])-eye)*8]; return (q,r) if full else q
    r=least_squares(res,list(c0)+([.97,bars['x0'],*bars['y']] if bars else []),loss='soft_l1',f_scale=2.); e,a=res(r.x,True); print(sec,np.round(r.x,2).tolist(),'| err',np.round(np.hypot(*a.T),1).tolist())
    P[str(sec)]=[*map(float,r.x[:5]),v.FOV,float(r.x[5])]; Q=json.load(open(JP)); Q[str(sec)]=P[str(sec)]; json.dump(Q,open(JP,'w'),indent=0); return r.x
def on(s,u,axis,val):
    """point where the pixel's ray meets the plane x=val or y=val"""
    p,d=ray(s,*u); t=(val-p[axis])/d[axis]; return np.round(p+d*t,2).tolist()
def pole(s,b,tops,dz=.15):
    q=gd(s,b,dz); print('  foot',np.round(q,2).tolist(),'heights',[hgt(s,b,t,q[2])[1] for t in tops]); return q
if __name__=='__main__':
    w=lambda x,y:(150+x/4,30+y/4)
    run(2188,[-121.5,-107,41.7,103,3,0],[((-124.95,-90.44,.15),w(475,903)),((-124.76,-96.08,.15),w(265,975))],dict(x0=-126.3,dir=-1,y=(-95.5,-89.3),px=[(0,'s',w(165,950)),(1,'s',w(85,938)),(2,'s',w(5,927)),(0,'n',w(415,890)),(1,'n',w(408,852))]))
    pole(2188,w(560,885),[w(552,145),w(552,250),w(525,425),w(525,490),w(545,615)]); print('  arm tip',on(2188,w(345,143),1,-88.5),'  second',on(2188,w(655,280),1,-88.5))
    print('  screen',on(2188,w(733,712),1,-82),on(2188,w(828,712),1,-82),'globes',on(2188,w(685,645),1,-87.5),on(2188,w(795,645),1,-87.5)); print('  redbox',gd(2188,w(605,865)))
    w=lambda x,y:(330+x/4,150+y/4)
    run(2184,[-120,-103,41.7,243,3,0],[((-124.95,-117.4,.15),w(395,412))],dict(x0=-126.3,dir=-1,y=(-118.3,-113.5),px=[(0,'n',w(825,490)),(0,'s',w(515,418)),(1,'n',w(925,475)),(1,'s',w(585,412)),(2,'s',w(655,405)),(2,'n',w(1005,465)),(3,'s',w(725,398)),(3,'n',w(1105,455)),(4,'n',w(1190,445))]))
    print('  basket1',gd(2184,w(385,412)),'basket2',gd(2184,w(312,385)),'panel',gd(2184,w(122,348)),gd(2184,w(207,348)),'busfront',gd(2184,w(430,345),0),gd(2184,w(555,318),0)); pole(2184,w(290,385),[w(287,20),w(287,60)]); pole(2184,w(122,348),[w(122,185),w(45,165)])
