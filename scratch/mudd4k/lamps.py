import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k'); from tri2 import *
P=film.poses('tour')['616']
def H(px,c): 
    p,r=ray('tour',616,px,c); t=(195.1-p[1])/r[1]; q=p+t*r; return np.round(q,2)
for n,px in (('near lamp',(1485,332)),('lamp2',(1223,515)),('lamp3',(1190,540)),('door near jamb R',(1530,620)),('camera',(1855,300))): q=H(px,P); q2=H(px,cam('tour',616)); print(n,q,'k',(q[0]-74.67)/3.357+10.5,'|',q2,(q2[0]-74.67)/3.357+10.5)
