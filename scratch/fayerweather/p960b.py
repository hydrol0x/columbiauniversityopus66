from pnp import *
import itertools
W=lambda k:47.22+k; xa=114.28; y=17.10; h=1.365; Q=json.load(open('../poses_pool.json')) if __import__('os').path.exists('../poses_pool.json') else None
print('pool960',Q.get('960') if Q else None)
def fit(pts,X0,Y0,prior):
    X=np.array([p[2:5] for p in pts],float); uv=np.array([p[:2] for p in pts],float)
    f=lambda p:[X0,Y0,p[0],p[1],p[2],55.5,p[3]]; r=least_squares(lambda p:(v.project(X,f(p),v.K1)[0]-uv).ravel(),[prior[2],prior[3],prior[4],prior[6]],loss='soft_l1',f_scale=2.); return r.cost,f(r.x),(v.project(X,f(r.x),v.K1)[0]-uv)
def grid(o,L,prior,xs,ys):
    pts=[((u-o)/4,q/4,x,yy,W(z)) for u,q,x,yy,z in L]; R=[(fit(pts,a,b,prior)) for a in xs for b in ys]; R.sort(key=lambda t:t[0]); return R
L=[(218,218,xa-h,y,15.40),(362,235,xa+h,y,15.40),(200,408,xa-h,y,11.35),(345,420,xa+h,y,11.35),(190,465,xa-1.38,y,10.07),(340,480,xa+1.38,y,10.07),(165,688,xa-1.36,y,5.78),(325,697,xa+1.36,y,5.78),(168,86,111.67,17.17,17.93),(135,715,xa-1.94,16.72,5.08),(345,728,xa+1.94,16.72,5.08),(0,985,110.5,16.95,.24),(415,992,117.6,16.95,.24)]
for t in grid(0,L,Q['960'],np.arange(112,122,1.),np.arange(-20,-7,1.))[:6]: print(round(t[0],1),np.round(t[1],2).tolist())
R=[t for t in grid(0,L,Q['960'],np.arange(116,118.1,.5),np.arange(-20,-7,.5))]; print(R[0][0],np.round(R[0][1],2).tolist(),R[0][2].round(1).tolist())
