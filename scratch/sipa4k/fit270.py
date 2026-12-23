import json,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/sipa4k/'; sys.path.insert(0,S)
import ba; from ba import proj
from scipy.optimize import least_squares
P=np.load('/tmp/claude-0/s/948675706019/scratchpad/sipa_big/x3.npy'); D=48.4
B=json.load(open(S+'ba.json')); c0=np.array(B['c']['drone1:270'])
# (film crop px) , (ours crop px) on Wien's tower, crop origin 500,780
W=[((513,508),(515,508)),((497,125),(497,125)),((882,107),(887,105)),((627,121),(631,120)),((752,115),(752,113)),((640,262),(642,262)),((762,252),(761,252)),((508,274),(509,274)),((889,226),(894,228)),((974,218),(977,220)),((1054,212),(1057,214)),((1128,205),(1131,207)),((1201,200),(1204,202)),((1335,188),(1337,190)),((962,100),(968,98)),((1044,95),(1048,97)),((1120,93),(1123,93))]
X=[];uv=[];wt=[]
for f,o in W:
    u,v=(o[0]+4+500)/2,(o[1]+4+780)/2; X.append(P[int(v),int(u)]); uv.append((f[0]+4+500,f[1]+4+780)); wt.append(1)
print(np.round(X[:4],2))
# joints of the wall south of the lawn, x4 crop: x/1.6+1500, (y+150)/1.6+1700
J=[(104,103),(187,126),(287,158),None,None,(601,250),(713,281),(830,317),(952,352),(1080,388),(1213,430),(1352,468),(1500,512)]
p=(203.52-175.53)/18
for k,j in enumerate(J,1):
    if j: X.append((203.52-p*k,-17.95,D+1.36)); uv.append((j[0]/1.6+1500,(j[1]+150)/1.6+1700)); wt.append(1)
X.append((196.24,-14.45,D+.885+3.2)); uv.append((1770,1717)); wt.append(.6)
X=np.array(X,float); uv=np.array(uv,float); wt=np.array(wt)
def r(x): return ((np.array([proj(x,q) for q in X])-uv)*wt[:,None]).ravel()
for fr in ([0,1,2,3,4,6],[0,1,2,3,4,5,6]):
    def g(y): c=c0.copy(); c[fr]=y; return r(c)
    s=least_squares(g,c0[fr],loss='soft_l1',f_scale=4,x_scale='jac'); c=c0.copy(); c[fr]=s.x; R=g(s.x).reshape(-1,2); print(np.round(c,3),'rms',np.sqrt((R**2).mean()).round(1)); print(np.round(R,0).astype(int).tolist())
if len(sys.argv)>1: B['c']['drone1:270']=[float(q) for q in c]; json.dump(B,open(S+'ba.json','w'))
