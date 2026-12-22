import os,sys,math; os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np, ray as R
def pj(sec,p):
    c=R.P[str(sec)];q=R.basis(c[3],c[4],c[6])@(np.array(p,float)-np.array(c[:3]))
    if q[2]<.1: return None
    x=q[:2]/q[2];r2=x@x;x=x*(1+R.K1*r2+R.K2*r2*r2);F=R.H/2/math.tan(math.radians(c[5])/2);return np.round(x*F+[R.W/2,R.H/2],1)
if __name__=='__main__':
    for p in sys.argv[2:]: print(p,pj(sys.argv[1],eval('('+p+')')))
