import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hamilton'); from rd import *
for b,S,F in blds():
    if b[0] in (1084845,):
        for t,q in F: print(t,len(q),'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),q[:,2].min(),q[:,2].max()))
