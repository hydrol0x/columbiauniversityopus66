import numpy as np,sys
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/uris'); import os; os.chdir('/tmp/claude-0/s/948675706019/scratchpad/uris')
from cma import *
q=np.load('curlq.npy'); S,P,T,V=model(q,2)
print(len(P)); print('{'+', '.join('{{%.2ff, %.2ff, %.2ff}, {%.2ff, %.2ff, %.2ff}}'%(*p,*u) for p,u in zip(P,V))+'}')
print('zmin',S[:,:,2].min(),'zmax',S[:,:,2].max()); print(np.round(S[0],2).tolist(),np.round(S[-1],2).tolist())
