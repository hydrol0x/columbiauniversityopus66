from fit import *
def U(p): return np.round([8.80-p[1],p[2],p[0]-65.65],3)   # u, z, depth
a='tour:896'; o=lambda x,y:(2200+x,960+y)
print('pier base foot, plane 0', U(on(a,o(525,780),0,65.65)))
print('pier base top/brick bottom', U(on(a,o(512,707),0,65.65)))
zf=U(on(a,o(525,780),0,65.65))[1]
for n,p in dict(plinth_front_right=(398,797),plinth_front_left=(138,752),step1_edge_l=(0,1000),step1_edge_r=(885,825)).items(): print(n,U(on(a,o(*p),2,zf)))
for n,p in dict(plinth_top_right=(400,750),plinth_top_left=(140,720)).items(): print(n,U(on(a,o(*p),2,zf+.18)))
# cheek: top slab corners
for n,p in dict(sill_l=(603,588),sill_lb=(603,612),cheek_foot_corner=(1285,980),torus_front=(1290,855),lamp_base_fl=(690,585)).items(): print(n,p)
b='tour:894'; r1=lambda x,y:(x,y)
# lintel: left corner where band meets; known z 55.06 top edge of band -> pier corner (1110,465)
print('pier band top corner', U(on(b,(1110,462),2,55.06)), 'lintel band top start', U(on(b,(1100,520),2,55.06)))
print('abacus corner front right (z 54.55 top)', U(on(b,(1225,645),2,54.55)))
print('cornice pier corner top z56.76', U(on(b,(1283,122),2,58.4)), U(on(b,(1330,255),2,56.76)))
