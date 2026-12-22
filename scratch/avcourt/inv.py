import sys,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F, numpy as np
F.view('drone2:448'); F.size(3840,2160); c=json.load(open(S+'avcourt/over.json'))['drone2:448']; ZF=47.22; XC=100.09; D=50.50
def at(px,py,out,x0=1500,y0=300,k=1.2,sx=15,sy=5):
    u=np.array([x0+px/k-sx,y0+py/k-sy]); A=np.zeros(2)
    f=lambda A:F.v.project(np.array([[XC-out,D-A[0],ZF+A[1]]]),c)[0][0]-u
    for _ in range(12):
        r=f(A); J=np.stack([(f(A+d)-r)/1e-3 for d in np.eye(2)*1e-3],1); A=A-np.linalg.solve(J,r)
    return A.round(2)
for n,px,py,out in [('light1 top',420,795,-.6),('light1 bot',420,905,-.6),('ledge',420,925,-.5),('ledge bot',420,965,-.55),('light2 top',420,985,-.6),('light2 bot',420,1112,-.6),('leaf top',420,1165,-.6),('rleaf right',545,1140,-.6),('rleaf left(mid)',413,1165,-.6),('left leaf L',335,1165,-.6),('glass top',480,1188,-.6),('glass bot',480,1392,-.6),('panel top',480,1420,-.6),('panel bot',480,1535,-.6),('leaf bot',480,1580,-.6),('handle',430,1400,-.55),('poster tl',461,1272,-.6),('poster br',503,1335,-.6),
 ('jamb stone back R',597,765,-.3),('stone base top',335,1592,.1),('stone base bot',350,1665,.1),('bench top R',795,1500,.4),('bench bot',805,1560,.4),('plinth cap top',820,1335,.1),('leaf col bot',215,875,.4),('V bottom',230,772,.45),('arch out L',262,683,.13),('arch out R',722,690,.13),('name L',270,625,.1),('name R',687,625,.1),('name top',480,602,.1),('name bot',480,645,.1),('egg top',480,530,.3),('egg bot',480,551,.2),('soffit',480,520,.66),('lip',480,437,.72),('slope top',480,372,.17),('frame bot',480,368,.2),('frame top',480,198,.2),('shelf top',480,165,.35),('oval bottom out',480,60,.15)]: print(n,at(px,py,out))
