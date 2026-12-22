import sys,os,json,numpy as np; sys.path.insert(0,'tools'); import video_match as V
from scipy.optimize import least_squares
L={'a':(16.64,156.76,47.2),'b':(31.01,159.99,47.4),'c':(30.9,156.6,47.35),'d':(30.99,149.46,46.8),'e':(36.92,142.21,46.28),'f':(26.3,149.5,47.3)}
F={552:dict(L=dict(a=(310,155),b=(284,170),c=(310,171),d=(365,170)),W={0:273,1:307,2:344,3:381,4:418},v=149,g=(-14,156.8,48.8,1,1)),
560:dict(L=dict(a=(292,144),b=(242,175),c=(278,176),d=(351,177)),W={1:267,2:310,3:355,4:400,5:440},v=153,g=(-4,156,48.8,-4,2)),
572:dict(L=dict(b=(273,120),c=(351,120),d=(511,124),g=(584,124)),W={0:250,1:323,2:393,3:465,4:530,5:595},v=None,g=(16.8,159.1,48.5,-4.8,-1)),
576:dict(L=dict(b=(143,62),c=(279,71),d=(492,94),e=(512,122),g=(566,101)),W={0:125,1:225,2:314,3:391,4:457,5:512},v=None,g=(18,158,48.4,-20,0))}
S=sorted(F); 
def unpack(p): return {s:p[i*6:i*6+6] for i,s in enumerate(S)},p[-6:]
def cam(q): return np.array([q[0],q[1],q[2],q[3],q[4],V.FOV,q[5]])
def res(p):
    P,(y0,pt,h,zw,gx,gy)=unpack(p); R=[]
    for s in S:
        c=cam(P[s]); f=F[s]
        for k,(u,v) in f['L'].items():
            x,y,z=L[k] if k!='g' else (gx,gy,46.9); m,_=V.project(np.array([[x,y,z+h]]),c); R+=list(m[0]-(u,v))
        for k,u in f['W'].items():
            m,_=V.project(np.array([[47.7,y0-pt*k,zw]]),c); R.append(m[0][0]-u)
            if f['v']: R.append((m[0][1]-f['v'])*.5)
        R+=[P[s][5]*2,(P[s][2]-f['g'][2])*40]
    R+=[(zw-55.22)*60,gx-30,(gy-147)]
    return np.array(R)
p0=np.concatenate([np.r_[F[s]['g'],0] for s in S]+[[163,6.68,4.35,55.3,31,146]]); r=least_squares(res,p0,loss='soft_l1',f_scale=2)
P,q=unpack(r.x); print('y0 %.2f pitch %.3f h %.2f zw %.2f g %.2f %.2f cost %.1f'%(*q,r.cost)); K=json.load(open(os.environ['POSES']))
for s in S: print(s,np.round(P[s],2)); K[str(s)]=[round(float(v),3) for v in cam(P[s])]
json.dump(dict(sorted(K.items(),key=lambda q:int(q[0]))),open(os.environ['POSES'],'w'),indent=0); print(np.round(res(r.x),1))
