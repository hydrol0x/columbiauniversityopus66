import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k'); from rect import *
V=[('tour',644),('tour',646),('tour',648),('tour',650),('tour',652),('tour',590),('tour',588),('tour',584),('kid',1160),('kid',1182),('feb21',720),('feb21',712)]
o=[cyl(f,s,150,325,45.8,51.6,10) for f,s in V]
for k in range(3): cv2.imwrite(S+f'mudd4k/d1{"abc"[k]}.jpg',np.vstack(o[4*k:4*k+4]))
