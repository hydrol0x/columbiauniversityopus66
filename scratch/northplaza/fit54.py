import sys,json,numpy as np
from scipy.optimize import least_squares
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F; v=F.v
W,H=4096,2304; k=1/.55; f=1382.1*W/2000
def full(u,w): return np.array([u*k,1450+w*k])
Z=47.05
pts=[((-50.2,138.5,Z),full(941,80)),((-42.28,138.5,Z),full(1695,82)),((-45.2,132.6,Z),full(1422,157)),((-50.2,138.5,47.41),full(943,42)),((-42.28,138.5,47.41),full(1696,40))]
lines=[(127.52,full(0,360),full(1870,412))]
def cam(c,P): q=(np.asarray(P,float)-c[:3])@v.basis(c[3],c[4],c[5]).T; return np.stack([q[...,0]/q[...,2]*f+W/2,q[...,1]/q[...,2]*f+H/2],-1)
def ground(c,p,z=Z): d=np.array([(p[0]-W/2)/f,(p[1]-H/2)/f,1.])@v.basis(c[3],c[4],c[5]); t=(z-c[2])/d[2]; return np.array(c[:3])+d*t
def res(c):
    r=[]
    for P,q in pts: r+=list((cam(c,P)-q))
    for y,a,b in lines: r+=[(ground(c,a)[1]-y)*200,(ground(c,b)[1]-y)*200]
    return np.array(r)
best=None
for x in (-50,-47,-44):
    for yw in (80,95,110):
        for sg in (-3,3):
            s=least_squares(res,[x,123.5,48.4,yw,sg,0],loss='soft_l1',f_scale=6,max_nfev=300)
            if best is None or s.cost<best.cost: best=s
c=best.x; print('cam',c.round(3).tolist(),'cost',round(best.cost,1)); print('res',res(c).round(1).tolist()); json.dump(list(map(float,c)),open('p54.json','w'))
for n,(u,w) in dict(turnL=(705,231),turnM=(1290,243),turnR=(1850,254),greyfarL=(20,295),greyfarR=(590,307),greynearR=(708,230),pinkR=(800,145),bandlineL=(0,437),bandlineR=(780,470),bandtopM=(1088,393),stoneL=(1050,470),b1=(1430,250),b2=(1430,392)).items(): print(n,ground(c,full(u,w)).round(2).tolist()[:2])
