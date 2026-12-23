from pose import *
T=(267.35,46.8); 
solve(1100,[(*T,102.9,127,62),(*T,75,121.3,140),(232.6,-13.45,66.3,295,146.5),(232.6,-16.95,66.3,310.7,146),(232.95,-22.7,58,338.7,185),(175.6,-18.0,48.4,246.5,257.5),(175.6,-18.0,49.42,246.5,229)],[158,-19,50,3,6],sc=1,wz=5,lines=[(217.9,27.35,[(65,160),(76,30)])])
solve(1104,[(*T,102.9,211.2,92),(267.35,-20,102.9,410,68.8),(*T,75,208.5,165),(232.6,-13.45,66.3,377,162.5),(232.6,-16.95,66.3,393.7,162),(232.95,-22.7,63.3,424.5,170.7),(175.6,-18.0,49.42,392,252.5)],[160,-17,50,12,8],sc=1,wz=5,lines=[(217.9,27.35,[(168.75,60),(163.75,180)])])
from gp import *
Kp.update(json.load(open(PF)))
k=dict(sc=1.9,ox=0,oy=0)
for s in (1100,1104):
  print(s,'sipa R edge',[VY(s,u,v,27.35,sc=1.,ox=0,oy=0) for u,v in ([(65,160),(76,30)] if s==1100 else [(168.75,60),(163.75,180)])])
for n,u,v in [('trough top near',1210,500),('trough top far',720,430),('trough bot near',1150,590),('trough bot far',760,470),('pave edge',1200,680),('pave edge far',800,505)]: print(n,G(1100,u,v,50.34 if 'top' in n else 49.4 if 'bot' in n else 48.4,**k))
for n,u,v in [('trough top near',1200,1163-684),('trough top far',960,1137-684),('trough bot near',1200,1232-684),('trough bot far',1000,1190-684)]: print(n,G(1104,u,v,50.34 if 'top' in n else 49.4,**k))
# box: W end bottom edge corners and far end
for n,u,v in [('W end bot N corner',595,70),('W end bot S',900,65),('far N bot',622,325),('far S bot',690,325)]: print(n,[VX(1100,u,v,x,**k).tolist() for x in (163,165,175,180)], G(1100,u,v,53.3,**k),G(1100,u,v,54,**k))
for n,u,v in [('far bot',883,349),('far top',860,186),('near bot',1216,20),('soffit far line right',1216,275)]: print(n,G(1104,u,v,53.3,**k),G(1104,u,v,54,**k),[VX(1104,u,v,x,**k).tolist() for x in (175,180,195)])
