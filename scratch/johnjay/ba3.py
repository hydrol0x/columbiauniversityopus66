from pj import *
from scipy.optimize import least_squares
PW=lambda t,z:(55.10-(t/23.7)*.08,-237.40-t,z)
obs={
'1610':dict(corner=[(0,48,150),(0,43,200)],arch={0:((80,95),(112,101),(95,72.5)),1:((133,113),(154,118),(143,100.5)),2:((171,128),(183.5,131),(178,120)),3:((192,138),(200.5,141),(196.5,130.5))},soff=[(0,47,29)],top=[]),
'1622':dict(corner=[(23.71,88.5,120)],arch={6:((35,103),(66,108),(50,81)),5:(None,(4,78),None)},soff=[(23.71,90,84)],belt=[(23.71,88,64)],ground=[(23.71,88.5,216)]),
'1666':dict(corner=[(0,373,165),(6.84,442,40)],arch={3:((555,97),(635,78),(601,50)),2:((473,131),(514,122),(496,103)),1:((414.5,158),(438.5,152),(427,137)),0:((383,168),None,(391,155))},soff=[(0,373,152),(6.84,452,111)],belt=[(6.84,446,77)]),
'1670':dict(corner=[(0,403,160),(6.84,506,30)],arch={2:((554,112),(628,103),(593,78)),1:((463,145),(499,139),(484,120)),0:((417,158),(440,153),(430,141))},soff=[(0,403,138),(6.84,507,95)],belt=[(6.84,508,52)])}
g0={'1610':[48,-229,268,7,0],'1622':[47.5,-247,275,7,0],'1666':[47,-258,80,7,0],'1670':[48.5,-252,82,5,0]}
secs=list(obs)
def run(N,free=False,verbose=1):
    # shared: first arch offset a, spacing s, hw, ztop, zsoff, zbelt ; per-cam x y yaw pitch roll ; eye1666
    x0=[1.9,3.3,.88,45.2,45.7,47.5]+sum([g0[s] for s in secs],[])+[16.87/(N-2)*.95,41.2]
    cam=lambda p,s:(lambda q:[q[0],q[1],p[-1] if s=='1666' else 41.4,q[2],q[3],55.5,q[4]])(p[6+5*secs.index(s):11+5*secs.index(s)])
    def res(p,full=0):
        r=[];T=[]
        def ob(s,t,z,uv,cp,n):
            q,_=vm.project(np.array([PW(t,z)]),cam(p,s),vm.K1); d=((q[0,0]-uv[0])*cp[0],(q[0,1]-uv[1])*cp[1]); r.extend(d); T.append((s,n,np.round(d,1).tolist()))
        ctr=lambda i:p[0]+p[1]*i if i<2 else 15.28+(((i if i<4 else i+N-7)-2)-(N-3)/2)*p[-2]
        for s,o in obs.items():
            for t,u,v in o['corner']: ob(s,t,42,(u,v),(1,0),'corner')
            for i,(l,rr,tt) in o['arch'].items():
                c=ctr(i)
                if l: ob(s,c-p[2],p[3]-p[2],l,(1,.5),f'a{i}l')
                if rr: ob(s,c+p[2],p[3]-p[2],rr,(1,.5),f'a{i}r')
                if tt: ob(s,c,p[3],tt,(.5,1),f'a{i}t')
            for t,u,v in o['soff']: ob(s,t,p[4],(u,v),(0,1),'soff')
            for t,u,v in o.get('belt',[]): ob(s,t,p[5],(u,v),(0,1),'belt')
            for t,u,v in o.get('ground',[]): ob(s,t,39.79,(u,v),(0,1),'g')
        for k,s in enumerate(secs): r.append(p[10+5*k]*1.5)
        r+=[(p[-1]-41.2)*2]
        return T if full else np.array(r)
    s=least_squares(res,x0,loss='soft_l1',f_scale=1.5,x_scale=np.maximum(np.abs(np.array(x0))*.01,.05),max_nfev=150); p=s.x
    print(N,'cost %.1f'%s.cost,'a %.2f s %.2f hw %.2f top %.2f soff %.2f belt %.2f'%tuple(p[:6]),'tower spacing',round(p[-2],2))
    if verbose: print({s:np.round(cam(p,s),2).tolist() for s in secs}); print([t for t in res(p,1) if max(map(abs,t[2]))>2.5])
    return s.cost,{s:cam(p,s) for s in secs},p
if __name__=='__main__':
    b=min((run(N) for N in (6,7,8)),key=lambda q:q[0]); json.dump(b[1],open('ba3.json','w'))
