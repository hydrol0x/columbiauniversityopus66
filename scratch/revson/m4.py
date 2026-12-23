from gp import *
s=1148
P=lambda n,u,v,z=ZD: print(n,G(s,u,v,z))
for n,u,v in [('bed corner NE base',370,832),('bedN side W',285,740),('red/tan near',385,765),('red/tan far',820,630),('grey band R',525,592),('grey band L',225,635),('drum base',90,598),('drum L',0,575),('drum R',238,575),('planter L',527,592),('planter R',918,612),('planter F mid',870,625),('trash',525,563),('table foot',1035,640),('rail posts',335,540),('rail post2',434,546),('well curb L',1220,630),('well curb corner',1340,633),('rail post end',1395,645),('niche',1400,600),('casa SW base',985,560)]: P(n,u,v)
print('bed h',up(s,G(s,370,832),380,712)); print('planter h',up(s,G(s,918,612),918,570),up(s,G(s,870,625),870,578)); print('table h',up(s,G(s,1035,640),1035,552))
print('rail h',up(s,G(s,434,546),434,488), up(s,G(s,1395,645),1395,545),up(s,G(s,1222,630),1222,533)); print('points h',up(s,G(s,120,600),120,518),up(s,G(s,120,600),120,368))
