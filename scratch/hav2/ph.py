from kidfit import *
import pickle
C,K=pickle.load(open('/tmp/claude-0/s/948675706019/scratchpad/hav2/ph2.pkl','rb'))
def ray(U,W):      # photo pixels
    xy=(np.array([U*1.92,W*1.92])-[1920,1080])/v.focal(C[5]); q=xy.copy()
    for _ in range(20): q=xy/(1+K*(q@q))
    B=v.basis(C[3],C[4],C[6]); return np.array(C[:3]),q[0]*B[0]+q[1]*B[1]+B[2]
def X(U,W,x): o,d=ray(U,W); g=o+d*(x-o[0])/d[0]; return round(float(g[1]),2),round(float(g[2]),2)
def Z(U,W,z): o,d=ray(U,W); g=o+d*(z-o[2])/d[2]; return round(float(g[0]),2),round(float(g[1]),2)
pc=lambda u,w:(560+u/8,765+w/8); pd=lambda u,w:(560+u/8,590+w/8); pa=lambda u,w:(1050+u/3.397,600+w/3.397)
