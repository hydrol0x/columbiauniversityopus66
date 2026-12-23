# cameras of the photographs against a given set of dims (the model's)
import b4,json,numpy as np
from b4 import *
def refit(dd,ks=('14','08','290','294')):
    d=mkd([dd.get(n,pr[n][0]) for n in names]); out={}; j=json.load(open('b4.json'))
    for k in ks:
        def q(p,full=False):
            uv=pred(k,p[:7],p[7],d); e=np.array([[(uv[i,0]-o[3])*o[5],0 if o[4] is None else (uv[i,1]-o[4])*o[5]] for i,o in enumerate(O[k])]); return e if full else np.concatenate([e.ravel()/3,(np.array(p[:7])-cams[k][0])/(np.array(cams[k][1])*[5,5,5,5,5,.4,5]),[p[7]/.015*0+p[7]*1e3]])
        r=least_squares(q,np.r_[j[k],0],loss='soft_l1',x_scale=np.r_[[1]*7,.01]); e=q(r.x,True); out[k]=list(map(float,r.x[:7])); print(k,np.round(r.x[:7],3).tolist(),'rms',round(float(np.sqrt((e**2).mean())),2),'worst',sorted([(round(float(np.abs(a).max()),1),o[6][:40]) for a,o in zip(e,O[k])])[-4:])
    return out
M=dict(xp=3.15,rp=.98,rm=1.24,hw=.56,hm=.82,PV=5.08,X2=6.62,X3=8.05,Y3=6.60,X1=8.55,s2=.40,xw=-10.45,sw=.80,lw=.90,W=-12.57,xe1=10.86,se=.80,le=.90,xe2=14.95,tw=.59,E=17.52,A=6.22,B=8.40,BP=8.60,ra=1.62,rb=1.59,rd=.11,CX=19.17,CY=4.64,PX=19.62,PY=5.137,zs1=50.26,zh1=53.38,zl1=53.68,zt=54.65,zs2=55.24,zh2=58.07,zl2=58.33,za=58.58,zt2=59.35)
if __name__=='__main__': json.dump(refit(M),open('cam.json','w'))
