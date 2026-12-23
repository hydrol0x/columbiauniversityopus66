from pj import *
from scipy.optimize import least_squares
# west wall: x=55.10.., t = metres south of the wing's NW corner
PW=lambda t,z:(55.10-(t/23.7)*.08,-237.40-t,z)
secs=['1610','1622','1666','1670']
g0={'1610':[47,-229,285,7,0],'1622':[47.5,-247,275,7,0],'1666':[47,-262,75,7,0],'1670':[47.5,-256,72,7,0]}
# observations: (sec, kind, params, uv, comp)
O=[]
def c(s,t,z,uv,comp=(1,1)): O.append((s,t,z,uv,comp))
# corners (known t), u only
c('1610',0.,42,(48,150),(1,0)); c('1610',6.84,51,(141,20),(1,0)); 
c('1622',23.71,43,(88.5,120),(1,0)); c('1622',23.71,'g',(88.5,216),(0,1))
c('1666',0.,43,(373,165),(1,0)); c('1666',6.84,52,(442,40),(1,0)); c('1666',6.84,'belt',(446,77),(0,1))
c('1670',0.,43,(403,160),(1,0)); c('1670',6.84,52,(505.5,25),(1,0)); c('1670',6.84,'belt',(508,41),(0,1))
def arch(s,i,l,r,top):
    if l: c(s,('a',i,-1),'spr',l)
    if r: c(s,('a',i,1),'spr',r)
    if top: c(s,('a',i,0),'top',top)
arch('1610',0,(80,95),(112,101),(95,72.5)); arch('1610',1,(133,113),(154,118),(143,100.5)); arch('1610',2,(171,128),(183.5,131),(178,120)); arch('1610',3,(192,138),(200.5,141),(196.5,130.5))
arch('1622',5,(35,103),(66,108),(50,81)); arch('1622',4,None,(4,78),None); c('1622',23.71,'belt',(88,64))
arch('1666',2,(555,97),(635,78),(601,50)); arch('1666',1,(473,131),(514,122),(496,103)); arch('1666',0,(414.5,158),(438.5,152),(427,137))
arch('1670',2,(554,112),(628,103),(593,78)); arch('1670',1,(463,145),(499,139),(484,120)); arch('1670',0,(417,158),(440,153),(430,141))
def main(n=6,mp=None):
    mp=mp or {}
    x0=[1.9+3.9*i for i in range(6)]+[.88,45.2,49.6,39.8]+sum([g0[s] for s in secs],[])+[41.2]
    def cam(p,s): q=p[10+5*secs.index(s):15+5*secs.index(s)]; return [q[0],q[1],p[30] if s=='1666' else 41.4,q[2],q[3],55.5,q[4]]
    def res(p,full=0):
        r=[];T=[]
        for s,t,z,uv,cp in O:
            if isinstance(t,tuple): i=mp.get((s,t[1]),t[1]); tt=p[i]+t[2]*p[6]
            else: tt=t
            zz=p[7] if z=='top' else p[7]-p[6] if z=='spr' else p[8] if z=='belt' else p[9] if z=='g' else z
            q,_=vm.project(np.array([PW(tt,zz)]),cam(p,s),vm.K1); d=((q[0,0]-uv[0])*cp[0],(q[0,1]-uv[1])*cp[1]); r+=d; T.append((s,t,z,np.round(d,1).tolist()))
        for k,s in enumerate(secs): r+=[(p[14+5*k])*1.]
        r+=[(p[30]-41.2)*2,(p[8]-49.6)*3,(p[9]-39.77)*10,(p[7]-45.2)*2]; d=np.diff(p[:6]); r+=list((d-d.mean())*2)
        return T if full else np.array(r)
    s=least_squares(res,x0,loss='soft_l1',f_scale=1.5,x_scale=np.maximum(np.abs(np.array(x0))*.01,.05),max_nfev=400); p=s.x
    print('cost',s.cost,'arches',p[:6].round(2),'hw %.2f top %.2f belt %.2f g %.2f'%tuple(p[6:10])); print({s:np.round(cam(p,s),2).tolist() for s in secs}); print([t for t in res(p,1) if max(map(abs,t[3]))>2]); return {s:cam(p,s) for s in secs}
if __name__=='__main__':
    c6=main()
    # hypothesis with five arches: the last arch seen in 1622 is number 5
    c5=main(mp={('1622',5):4,('1622',4):3})
    json.dump(dict(c6=c6,c5=c5),open('ba2.json','w'))
