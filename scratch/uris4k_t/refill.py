import sys; sys.argv=['x']; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/uris4k_t')
from ob import *
import pickle; Mk=pickle.load(open(D+'masks.pkl','rb')); print(list(Mk))
for q in Mk: print(q,img(q).shape)
