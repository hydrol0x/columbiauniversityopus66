# tour cameras of fit.py in the local frame of the sundial (R1 = 1.22, z 0 = top of plinth)
import numpy as np, json
S='/tmp/claude-0/s/948675706019/scratchpad/'; x=np.load(S+'sundial/fit.npy'); P=json.load(open(S+'refvid/tour.poses.json')); k=1.22/x[2]; th=x[7]-np.pi/2
def cam(f):
    i=['148','150'].index(f); c=np.array(P[f],float)+np.array([x[10+6*i],x[11+6*i],x[12+6*i],x[13+6*i],x[14+6*i],0,x[15+6*i]]); q=(c[:3]-[x[0],x[1],42.06])*k; q[2]+=.221-x[4]*k; return [*q,*c[3:]]
