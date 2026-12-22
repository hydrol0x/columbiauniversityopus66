import numpy as np,math
from scipy.optimize import least_squares
def B(a,b,r):
    f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
XW=-118.38; YS=-186.86; h=.57
xs=(-111.45,-108.45,-105.42); S1,H1,S2,H2=40.83,42.54,43.72,45.27
P=[] # (X or None for unknown z idx, u,v)
def s(x,z,u,v,w=1): P.append((x,YS,z,u,v,w))
s(xs[0]-h,H2,528,16); s(xs[0]+h,H2,549,26); s(xs[0]+h,S2,549,103); s(xs[0]-h,S2,528,92)
s(xs[2]-h,H2,626.5,66.5); s(xs[2]+h,H2,640,72.5); s(xs[2]+h,S2,640,133.5); s(xs[2]-h,S2,626.5,125.5)
s(xs[0]+h,H1,552,148.5); s(xs[1]-h,H1,588.5,159); s(xs[1]+h,H1,604.5,163); s(xs[2]-h,H1,629.5,169); s(xs[2]+h,H1,643.5,173)
s(-98.92,None,698,140); s(XW,None,366,100)
W=[]
yw=(-184.57,-181.72,-179.89,-177.15)
def w(y,k,u,v): W.append((XW,y,k,u,v))
w(yw[0]-h,'h1',287,110); w(yw[0]+h,'h1',232.5,115.5); w(yw[0]-h,'s1',287,191.5); w(yw[1]-h,'h1',160,123); w(yw[1]+h,'h1',113,127.5); w(yw[1]-h,'s1',161,199.3); w(yw[2]-h,'h1',86.8,131); w(yw[2]+h,'h1',43,134.5); w(yw[2]-h,'s1',87.5,203)
w(yw[0]-h,'s2',286,26.7); w(yw[0]+h,'s2',237.5,33); w(yw[1]-h,'s2',159,46); w(yw[1]+h,'s2',119,52.5); w(yw[2]-h,'s2',85,58); w(yw[2]+h,'s2',47.5,62.5)
w(yw[0]-h,'hb',286,273.7); w(yw[2]-h,'hb',86.8,276)
K=['h1','s1','s2','hb']
def pj(p,X):
    q=(np.asarray(X)-p[:3])@B(p[3],p[4],p[5]).T; r=q[...,:2]/q[...,2:]; r2=(r**2).sum(-1,keepdims=True); return r*(1+p[7]*r2)*p[6]+[512,341.5]
def res(p,full=False):
    z=dict(zip(K,p[8:12])); r=[]
    for X in P:
        if X[2] is None: u=pj(p,[X[0],X[1],41.5]); r.append((u[0]-X[3],0)); continue
        u=pj(p,X[:3]); r.append((u[0]-X[3],u[1]-X[4]))
    for X in W: u=pj(p,[X[0],X[1],z[X[2]]]); r.append((u[0]-X[3],u[1]-X[4]))
    r=np.array(r); return r if full else np.r_[r.ravel(),p[7]*20]
best=None
for x in (-130,-136,-142):
  for y in (-188,-193,-198):
    for f in (700,1000,1300):
        a=math.atan2(-184-y,-116-x); p0=[x,y,39.8,a,.08,0,f,0,42.5,40.8,43.7,39.8]
        q=least_squares(res,p0,loss='soft_l1',f_scale=1.5,x_scale=[1,1,1,.05,.05,.05,100,.1,.1,.1,.1,.1])
        if best is None or q.cost<best.cost: best=q
p=best.x
if __name__=='__main__':
    print('cost',best.cost,'pos',p[:3].round(2),'ang',np.degrees(p[3:6]).round(2),'f',p[6].round(0),'k',p[7].round(3)); print(dict(zip(K,p[8:12].round(2)))); print(res(p,True).round(1).tolist())
    def onW(u,v,X=XW):
        q=least_squares(lambda t:pj(p,[X,t[0],t[1]])-[u,v],[-183,41]); return q.x
    def onS(u,v,Y=YS):
        q=least_squares(lambda t:pj(p,[t[0],Y,t[1]])-[u,v],[-108,43]); return q.x
    print('courses W at corner'); 
    for v in (18,60,102,144,187.5,229.3,272,312): print('  ',onW(361,v).round(2))
    print('FURNALD letters',onW(308,253),onW(342,246),onW(308,246.5),'cam lamps',onW(48,222),onW(81,220))
    print('S: paired window',onS(579.5,42.5),onS(611.5,58),onS(611,124),'mullion',onS(589,60))
    print('S terrace top slab',onW(364,218),onS(366,222),onS(450,215)); print('E corner',onS(698,140)); 
    for n,u,v in (('bed bottom at 600',600,30),('at 690 wall',698,92)): print(n,onS(u,v))
    print('--- gate line, plane x=-118.4')
    for n,u,v in (('slab W end top L',364,218),('slab top R',449,214.5),('slab bottom',368,226),('lintel bottom/door top',404,254),('jamb/door left',404,290),('pier L',449.5,240),('pier R',507,240),('pier top L',449.5,204),('pier top R',507,200),('gate leaf split',617,215),('gate split2',620,215),('Lpier L (747)',749,215),('Lpier R',806,215),('Lpier top',760,184),('Lpier R top',800,184),('Lerner wall L',972,215),('fence bar top 540',540,193),('fence top 700',700,188),('rail top 540',540,210),('Lerner lettering',985,225)):
        print(n,onW(u,v,-118.4).round(2),onW(u,v,-119.2).round(2))
    print('--- S windows');
    for n,u,v in (('F2A L',528,16),('F2A R',549,26),('F2B L',579.5,42.5),('F2B R',611.5,58),('F2C L',626.5,66.5),('F2C R',640,72.5),('F1A R',552,148.5),('F1B L',588.5,159),('F1B R',604.5,163),('F1C L',629.5,169),('F1C R',643.5,173),('F1B L bot',588.5,218),('F1C R bot',643.5,227),('F2A sill R',549,103),('F2B sill R',611,124),('F2C sill R',640,133.5)): print(n,onS(u,v).round(2))
    print('S courses at x=490,650:'); 
    for v in (46,75.5,106,130,160): print('   ',onS(480,v).round(2))
    for v in (75,91,107,125,142,155): print('   ',onS(655,v).round(2))
    print('letters plinth',onW(308,253,-118.64).round(2),onW(342,246,-118.64).round(2),onW(342,253,-118.64).round(2)); print('lamps',onW(41,227).round(2),onW(48,222).round(2),onW(81,220).round(2))
    print('corbel lines at u=620 S plane+.18:'); 
    for v in (36,43,50,57): print('   ',onS(640,v).round(2),onS(640,v,-187.28).round(2))
