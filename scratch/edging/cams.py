# cams.py OUT < lines "name preset x y eye yaw pitch fov": puts the eye above the ground
import sys,numpy as np
G=np.load('/tmp/claude-0/s/948675706019/scratchpad/edging/gz.npy'); o=open(sys.argv[1],'w')
for l in sys.stdin:
    q=l.split()
    if len(q)<8: continue
    x,y=float(q[2]),float(q[3]); z=G[int((y+330)/.25),int((x+320)/.25)]+float(q[4]); o.write(f'{q[0]} {q[1]} {x} {y} {z:.2f} {q[5]} {q[6]} {q[7]} 0\n'); print(q[0],round(float(z),2))
