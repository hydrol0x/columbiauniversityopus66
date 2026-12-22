from pnp import *
c=load(1982)
for z in (38.6,38.8,39.0): print(z,'foot L/R',[np.round(on(p,c,2,z),2)[:2].tolist() for p in ((952,666),(1152,666))])
for z in (40.0,40.2): print(z,'top',[np.round(on(p,c,2,z),2)[:2].tolist() for p in ((960,485),(1106,485))])
for x in (-99.6,-100.5,-101.5,-102.5): print('gate top-left at x',x,np.round(on((1136,404),c,0,x),2).tolist(),'right',np.round(on((1255,388),c,0,x),2).tolist(),'block left top',np.round(on((811,409),c,0,x),2).tolist(),'block right edge',np.round(on((938,560),c,0,x),2).tolist(),'post',np.round(on((944,388),c,0,x),2).tolist())
c=load(1966); print([np.round(on(p,c,1,y),2).tolist() for y in (-188.75,-189.4) for p in ((800*4/3,415*4/3),(800*4/3,330*4/3),(828*4/3,410*4/3))])
