import json,math,numpy as np,cv2
from curl0 import basis
from scipy.optimize import least_squares
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/'; P=json.load(open(W+'poses_mine.json')); F=180/math.tan(math.radians(55.5/2)); c=json.load(open('../poses_pool.json'))['256']; q=np.load('w_256.npz')
def world(x,y): z=q['z'][int(round(y)),int(round(x))]; return np.array(c[:3])+np.array([(x+.5-320)/F,(y+.5-180)/F,1])*z@basis(c[3],c[4],c[6])
cap=[(114,25,150.5,84),(152,25,186,85),(193,26,219.5,86),(232.5,27,252.5,87),(274,28.7,287.5,87),(317.5,30,322.5,88),(358,32.5,357,89),(396,33.7,389.5,90),(433,35.5,419.5,91)]
base=[(147.5,160,176.5,193),(188,161,212,193),(396,164,394,194),(434,165,427.5,194)]
ped=[(156,303.5,221,274),(426,300.5,397,274),(208,222,256,231),(378,220,363,231),(155,341,221,296),(426,335,397,296)]
A=[(a,b,world(m,n)) for a,b,m,n in cap+base+ped]; uv=np.array([[a,b] for a,b,_ in A]); X=np.array([x for *_,x in A]); w=np.r_[np.ones(13),np.ones(6)]
def pr(p,X): v=(X-p[:3])@basis(p[3],p[4],p[5]).T; return v[:,:2]/v[:,2:]*F+[320,180]
print(np.round(X[[0,8,9,12,13,14,15,16,17,18]],2).tolist())
r=least_squares(lambda p:((pr(p,X)-uv)*w[:,None]).ravel(),list(c[:5])+[0],loss='soft_l1',f_scale=2.,x_scale=[1,1,1,20,20,20]); print(np.round(r.x,3)); print(np.round(np.abs(pr(r.x,X)-uv),1).tolist()); P['256']=[float(v) for v in r.x[:5]]+[55.5,float(r.x[5])]; pass
print('signed model-film',np.round(pr(r.x,X)-uv,1).tolist())
for nm,ix in (('columns only',list(range(13))),('capitals+ped',list(range(9))+list(range(13,19)))):
    ix=np.array(ix); r2=least_squares(lambda p:(pr(p,X[ix])-uv[ix]).ravel(),list(c[:5])+[0],loss='soft_l1',f_scale=2.,x_scale=[1,1,1,20,20,20]); print(nm,np.round(r2.x,3)); print(np.round(pr(r2.x,X)-uv,1).tolist())
print('---- pedestal moved')
for d in ((0,0,0),(.09,1.14,.30),(.09,1.14,.0),(.09,.8,.30),(.09,1.14,.45)):
    Y=X.copy(); Y[13:]+=d; r3=least_squares(lambda p:(pr(p,Y)-uv).ravel(),[-.2,-57.5,46.9,85,4,0],loss='soft_l1',f_scale=2.,x_scale=[1,1,1,20,20,20]); print(d,'cost %.1f'%r3.cost,np.round(r3.x,2),np.round(pr(r3.x,Y)-uv,1).tolist())
