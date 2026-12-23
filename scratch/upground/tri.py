# tri.py s,x s,x ... (x of 960 on the ORIGINAL frame, near mid height) -> plan point and the miss of every ray
import sys; from hs import *
def tri(obs):
    A=np.zeros((2,2)); b=np.zeros(2); R=[]
    for s,U in obs:
        c=P[str(int(s))]; r=ray(c,U,1080.)[:2]; r=r/np.hypot(*r); M=np.eye(2)-np.outer(r,r); A+=M; b+=M@np.array(c[:2]); R.append((M,np.array(c[:2])))
    p=np.linalg.solve(A,b); return [round(float(q),2) for q in p],[round(float(np.linalg.norm(M@(p-o))),2) for M,o in R]
if __name__=='__main__': print(tri([(float(a.split(',')[0]),float(a.split(',')[1])*4) for a in sys.argv[1:]]))
