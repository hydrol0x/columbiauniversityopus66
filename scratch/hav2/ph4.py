import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hav2')
from ph import *
C,K=pickle.load(open('/tmp/claude-0/s/948675706019/scratchpad/hav2/ph4.pkl','rb'))
def ray(U,W):
    xy=(np.array([U*1.92,W*1.92])-[1920,1080])/v.focal(C[5]); q=xy.copy()
    for _ in range(20): q=xy/(1+K*(q@q))
    B=v.basis(C[3],C[4],C[6]); return np.array(C[:3]),q[0]*B[0]+q[1]*B[1]+B[2]
def ax(U,W,k,val): o,d=ray(U,W); g=o+d*(val-o[k])/d[k]; return g.round(2)
a1=lambda u,w:(u*1.0202/4,30+w*1.0202/4); a2=lambda u,w:(300+u*1.0563/11,295+w*1.0563/11)
