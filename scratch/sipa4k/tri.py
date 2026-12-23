import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/sipa4k'); from ba import *
C={k:np.array(P0['tour:%d'%k]) for k in (984,988,992,1008,1010)}
def tri(o):      # verticals: {frame:u}
    def r(x): return [ (proj(C[f],(x[0],x[1],49.4))[0]-u)/1 for f,u in o.items()]
    s=least_squares(r,[140,-25],loss='soft_l1',f_scale=20); return np.round(s.x,2),np.round(r(s.x))
def gr(f,u,v,z): d=ray(C[f],u,v); t=(z-C[f][2])/d[2]; return np.round(C[f][:2]+d[:2]*t,2).tolist()
P=lambda x,y=0:(x*2.981,y*2.981)
print('board',tri({984:2213,988:1755,1010:1567,1008:2500}))
print(' L edge',tri({984:1991,988:1655}),' R edge',tri({984:2436,988:1858}))
for z in (48.4,48.6,48.8): print(' feet',z,gr(988,1646,1825,z),gr(988,1854,1872,z))
print('tree1',tri({984:3082,988:3682,992:2039,1010:3085})); print('tree2',tri({984:3622,992:2620,1010:3518}))
for u,v in ((2039,1646),(2620,1669),(3187,1669),(3753,1669)): print(' tree foot 992',[gr(992,u,v,z) for z in (48.8,48.95,49.1)])
print('sculpt',tri({984:1960,988:2360,992:828,1008:1590*2.1134,1010:(765)*2.981}), 'plinth',tri({988:788*2.981,992:(1557-1288)*2.981,1010:765*2.981}))
print('plinth L',tri({988:734*2.981,992:(1496-1288)*2.981,1010:(735)*2.981}),'R',tri({988:842*2.981,992:(1618-1288)*2.981,1010:794*2.981}))
import itertools
for n,a,b in (('bench1',518,603),('bench2',733,818),('bench3',970,1067)): print(n,[gr(992,x*2.981,v*2.981,48.85) for x,v in ((a,573),(b,577))])
print('board top z', [ (f,round(float(C[f][2]+ (lambda d: d[2]/np.hypot(d[0],d[1])*np.hypot(129.55-C[f][0],-24.43-C[f][1]))(ray(C[f],u,v))),2)) for f,u,v in ((984,2213,1467),(988,1755,1124),(988,1755,1848),(1010,1567,1437))])
