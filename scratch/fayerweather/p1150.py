from pnp import *
c=lambda u,v:(155+u/7,75+v/7)
W=lambda k:47.22+k
xE=117.78; xc=118.2; pts=[]
for (u,v,x) in ((198,410,104.15),(343,393,109.2),(508,372,114.28)): pts.append((*c(u,v),x,yS,W(13.48)))
for (u,v,x) in ((195,628,104.15),(343,613,109.2),(505,603,114.28)): pts.append((*c(u,v),x,yS,W(8.02)))
for (u,v,y) in ((725,380,20.64),(842,408,24.98),(1342,545,55.74),(1385,555,60.04)): pts.append((*c(u,v),xE,y,W(13.48)))
for (u,v,y) in ((722,610,20.64),(840,630,24.98),(1342,702,55.74),(1383,705,60.04)): pts.append((*c(u,v),xE,y,W(8.02)))
for (u,v,y) in ((1062,655,35.47),(1147,672,40.39),(1217,688,45.30)): pts.append((*c(u,v),xc,y,W(8.02)))
p=solve(1150,pts,prior=json.load(open('poses.json'))['1148']); json.dump([float(q) for q in p],open('c1150.json','w'))
