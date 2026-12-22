from pnp import *
import json
z=np.load('h3/z.npy'); c0=json.load(open('h3/cam.json')); K=.75
prs=[(140,185,108,217),(211,357,180,397),(235,810,182,845),(522,752,472,782),(510,597,466,637),(797,742,746,778),(265,411,228,451),(754,518,711,560),(545,838,487,874),(712,831,657,873),(575,1104,515,1143),(754,1101,697,1146),(795,1388,740,1445),(813,1548,757,1592),(252,234,225,278),(826,203,795,251),(582,45,553,101)]
P=[];px=[]
for a,b,c,d in prs:
    u,w=1900+c/K,d/K; r=np.array([(u-1920)/v.focal(c0[5]),(w-1080)/v.focal(c0[5]),1])@v.basis(c0[3],c0[4],c0[6]); t=(98.54-c0[0])/r[0]; p=np.array(c0[:3])+r*t; P.append(p); px.append((1900+a/K,b/K))
P=np.array(P); print(P.round(2)[:4])
f,s=F.view('tour:1380'); c0=np.array(c0)
w=np.array([1,1,1,2,2,6,2])
r=least_squares(lambda d:np.concatenate([(proj(P,c0+d)-px).ravel()/3,d*w*.3]),np.zeros(7)); c=c0+r.x; print('offset',r.x.round(2),'resid',np.abs(proj(P,c)-px).max(1).round(1)); print(c.round(3).tolist())
json.dump(c.tolist(),open('h3/cs.json','w'))
W=-137.20; B=-136.82
q=lambda y,uv:on(c,'y',y,uv)
print('J0 J4 win1',q(W,(1378,1538)),q(W,(1372,1782))); print('J0 J4 win2',q(W,(1545,1590)),q(W,(1540,1793)))
print('sill course top/bottom near win1 (u 1400)',q(W-.1,(1400,1320)),q(W-.1,(1400,1345)))
print('corner edges: soffit, lower cornice tip',q(B-.14,(1733,620)),q(B-.3,(1741,905)),q(B-.14,(1722,960)))
print('eave corner',q(B-1.2,(1775,612)))
print('pavilion corner at base',q(W,(1612,1500)),q(W,(1612,1960)))
