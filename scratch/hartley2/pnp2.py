# pnp2.py: cameras from hand marks on the finished model; MARKS[sec]=(zoom,x0,y0,[(X,Y,x,y,z),...]); writes into OUT.json
import os; os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np,json,sys,math
from scipy.optimize import least_squares
from warpb import basis
F=180/math.tan(math.radians(55.5)/2); K1,K2=-.08,.01
def solve(marks,c0,sd=(2,2,1,20,20,6)):
    P=[];U=[]
    k,x0,y0,l=marks
    for m in l: U.append((x0+m[0]/k,y0+m[1]/k)); P.append(m[2:5])
    P=np.array(P,float);U=np.array(U,float); c0=np.array(c0,float); sd=np.array(sd)
    def pj(t): d=(P-t[:3])@basis(t[3],t[4],t[5]).T; x=d[:,:2]/np.maximum(d[:,2:],.05); r2=(x*x).sum(1,keepdims=True); return x*(1+K1*r2+K2*r2*r2)*F+[320,180]
    f=lambda t: np.concatenate([(pj(t)-U).ravel(),(t-c0)/sd]); r=least_squares(f,c0,loss='soft_l1',f_scale=1.5); return r.x,pj(r.x)-U
if __name__=='__main__':
    exec(open(sys.argv[1]).read()); src=json.load(open(sys.argv[2])); out=json.load(open(sys.argv[3])) if os.path.exists(sys.argv[3]) else {}
    for s,m in MARKS.items():
        c=(list(src[s])+[0])[:7]; t,e=solve(m,[*c[:5],c[6]]); print(s,np.round(t,2),'rms %.2f'%np.sqrt((e**2).mean())); print(np.round(e,1).tolist()); out[s]=[*map(float,t[:5]),55.5,float(t[5])]
    json.dump(out,open(sys.argv[3],'w'))
