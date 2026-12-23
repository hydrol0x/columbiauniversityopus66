import os,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'
sys.path.insert(0,S+'earl2v'); import gr
P=np.load(S+'earl2_private/pts.npy')[:,:3]
print('y\\x '+' '.join(f'{x:6d}' for x in range(-123,-44,4)))
for y in range(38,-41,-4):
    r=[]
    for x in range(-123,-44,4):
        q=P[(abs(P[:,0]-x)<.9)&(abs(P[:,1]-y)<.9)]; a=gr.at(x,y); r.append(f'{max(z for _,z in a)-np.percentile(q[:,2],6):6.2f}' if len(q)>3 and a else '   -  ')
    print(f'{y:4d}',' '.join(r))
