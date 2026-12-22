import sys,json,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd'); import fit as F, numpy as np
V=F.V; F.ZW=30; mx=F.mx; yS=173.42; P=[];U=[]
def a(x,y,z,u,v): P.append((x,y,z)); U.append((u/2.4,v/2.4))
L=lambda k:mx(k)-.64; R=lambda k:mx(k)+.64
a(L(0),yS,55.15,1103,523); a(R(0),yS,55.15,1192,522); a(L(0),yS,57,1095,435); a(R(0),yS,57,1175,432); a(L(0),yS,60.7,1060,287); a(R(0),yS,58.85,1145,353); a(L(0),yS,64.35,1027,175); a(R(0),yS,62.5,1100,223); a(L(0),yS,68.05,1003,83); a(R(0),yS,66.2,1065,125); a(L(1),yS,57,1297,430); a(R(1),yS,55.15,1395,519); a(L(1),yS,60.7,1232,282); a(R(1),yS,58.85,1318,347); a(28.0,170.0,53.3,378,575)
c,r=F.fit(P,U,[33,160,47.8,95,30,55.5,0]); print('588',np.round(c,2),np.sqrt((r**2).mean()).round(1)); print(np.round(r,1).tolist())
K=json.load(open(os.environ['POSES'])); K['588']=np.round(c,3).tolist(); K['632']=[33.0,197.81,47.82,170.47,-2.05,55.5,.64]
# 520 west wing and main block
P.clear(); U.clear(); C=.39; SP=3.565; S0=55.5; FL=4.67
W=[(1210,970,1245,1000,-4,4),]
def m(i,k,u0,v0,u1,v1): a(C+i*SP-.8,160.75,S0+k*FL+3.1,u0,v0); a(C+i*SP+.8,160.75,S0+k*FL,u1,v1)
m(-4,3,1238,1027-865,1278,1118-865); m(-4,2,1267,1113-865,1305,1203-865); m(-4,1,1292,1215-865,1333,1308-865); m(-4,0,1325,1335-865,1367,1432-865); m(-3,0,1395,1345-865,1433,1440-865); m(-3,2,1340,1125-865,1372,1210-865); m(-2,1,1437,1245-865,1468,1325-865)
a(-25.6,164.5,54.3,925,1487-865); a(-25.6,164.5,80.25,937,895-865); a(-19.71,160.75,53.75,1185,1480-865)
best=None
for x0 in (-45,-38,-30):
    for y0 in (130,140,148):
        c,r=F.fit(P,U,[x0,y0,47.9,65,20,55.5,0]); e=np.sqrt((r**2).mean())
        if best is None or e<best[0]: best=(e,c,r)
print('520',np.round(best[1],2),best[0].round(1)); print(np.round(best[2],1).tolist())
if best[0]<4: K['520']=np.round(best[1],3).tolist()
json.dump(K,open(os.environ['POSES'],'w'),indent=0)
