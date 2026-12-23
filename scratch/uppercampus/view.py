import sys; sys.path.insert(0,'tools'); sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/uppercampus')
import um,cv2,numpy as np
e=um.Srv(); R=[]
for i,q in enumerate(sys.argv[2:]):
    v=[float(a) for a in q.split()]; c=v[:5]+[v[5] if len(v)>5 else 55.5,0]; R.append(e.shot('v',c).rgb)
n=2 if len(R)>1 else 1
while len(R)%n: R.append(R[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]))
