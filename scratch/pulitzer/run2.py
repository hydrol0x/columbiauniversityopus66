from run1 import *
w40=[]
k=1/2.6
def add(c,X,t,b):
    w40.append((X*k,b*k,f'{c}',Yn,'Nbs'))
    if t: w40.append((X*k,t*k,f'{c}',Yn,'Nbh'))
add(S[1],1455,303,466);add(S[2],1183,310,470);add(S[3],925,None,470);add(S[4],695,333,473)
P[40]=w40; cams[40]=[-106.5,-105.4,42.1,-78.6,-1]
prior.update({1880:{2:(42.3,8)},1924:{2:(42.2,8)},1800:{2:(41.75,8)},38:{2:(42.05,8)},40:{2:(42.05,8)}})
for z in ['z4h','zBt','hr','Wbs','Wbh','hwW']: un.pop(z,None)
P[1800]=[p for p in P[1800] if p[0]!=147]
C,U,T=solve(cams,P,un,prior); report(C,U,T,3)
json.dump({str(s):[round(float(a),3) for a in c] for s,c in C.items()},open('my2.json','w'))
