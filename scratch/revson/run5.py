from ba2 import *
FR[992][3][7]=(161.9,-24.6,None,820,550,.1); FR[984][3][10]=(161.9,-24.6,None,1112,560,.1); FR[984][3][1]=('cx0','cy0','c2',627,552,.5)
FR[1060][3][4]=(117.7,-72.2,'k2',1117,594,.3)
FR[992][3].append((161.9,-24.6,75.5,804,76)); FR[984][3].append((161.9,-24.6,75.5,1065,74)); FR[980][3].append((161.9,-80.1,75.5,427,168))
import sys
z=float(sys.argv[1]) if len(sys.argv)>1 else None
if z: init['zd']=z
if __name__=='__main__':
    N,C=bundle(FR,init,cams,priors=dict(PR,fe=(67.9,.5),cx0=(148.3,.8),cx1=(161.8,.8),cy0=(-10.6,.8),cy1=(20,.8)),save=True,fix=('zd',) if z else (),eye=(1.62,.06,[984,992,1148,1192,1080,1060,980,1156,1168,1024]),quiet=bool(z))
    from ba import *
    print(z,{k:round(float(v),2) for k,v in N.items() if isinstance(k,str)})
