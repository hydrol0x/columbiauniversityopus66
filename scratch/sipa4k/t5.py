# blade: film points in drone1:270 and :282 against the built corners
import sys,json; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/sipa4k'); from ba import *
B=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/sipa4k/ba.json'))['c']; D=48.4; Z0=D+.885
def pt(o,yaw,x,z): return (o[0]+x*math.cos(yaw),o[1]+x*math.sin(yaw),Z0+z)
Q=[(-.36,.475),(-.24,.475),(.46,1.98),(.02,3.20)]
for k in ('drone1:270','drone1:282','drone1:276','drone1:278'):
    if k in B: print(k,[proj(np.array(B[k]),pt((196.2,-14.45),.20,*q)).round().tolist() for q in Q])
