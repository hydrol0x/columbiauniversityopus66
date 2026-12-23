import sys; sys.path.insert(0,'.')
import me,numpy as np
P=lambda *q:[(x*1.2755,y*1.2755+150) for x,y in q]
H=lambda *q:[(x*3,y*3) for x,y in q]     # contact sheet, tile coordinates
for t in (478,482,484,488): print(t,np.round(me.cam('tour:%d'%t),2))
# known checks: wing corner, sill ends
for t,p in (('tour:480',P((1022,760))[0]),('tour:478',H((433,407))[0]),('tour:482',H((180,355))[0])): print('sill end x=-54.9',me.X(t,-54.9,p).tolist(),'expect y 103.42 z 47.4..47.65')
# stair wall top near corner / bend
print('A front corner', me.meet(('tour:480',*P((663,808))[0]),('tour:478',*H((325,425))[0])))
print('B bend', me.meet(('tour:480',*P((865,805))[0]),('tour:478',*H((388,423))[0])))
print('C lower top corner', me.meet(('tour:480',*P((1250,1014))[0]),('tour:478',*H((517,502))[0])), me.meet(('tour:480',*P((1250,1014))[0]),('tour:482',*H((130,530))[0])))
print('awn R top front', me.meet(('tour:480',*P((1420,925))[0]),('tour:482',*H((272,458))[0])))
print('pier top corner', me.Z('tour:478',47.4,*H((720,433),(785,433),(722,555),(752,560),(785,563))))
print('low wall 482 z',me.Z('tour:482',45.0,*H((272,548),(360,495))).tolist())
print('low wall 488 top edges at z=45.0',me.Z('tour:488',45.0,*H((190,720-10),(545,510),(255,710),(560,530))).tolist())
