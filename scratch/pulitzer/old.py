import math,json,numpy as np,sys
from ba2 import V
from scipy.optimize import least_squares
XW='-117.73+d'; YN='-120.92-d'
S=[None,-113.6,-109.3,-105.0,-100.8]
yW=lambda k: f'(-128.98+{(2-k)}*sW)'     # W1 = north
P=[]
a=lambda px,py,X,Y,Z,u='uv',w=1: P.append((px,py,X,Y,Z,u,w))
for k,(l,r,h4l,h4r,h3l,h3r,b4,b3) in {1:(319,334.7,213.5,218,284,287,257,327),2:(361.5,376,227.5,231,293.5,297,267,334),3:(400.5,414,239,242,302.5,305.5,278,341)}.items():
    a(l,h4l,XW,yW(k)+'+hw','z4h');a(r,h4r,XW,yW(k)+'-hw','z4h');a(l,h3l,XW,yW(k)+'+hw','z3h');a(r,h3r,XW,yW(k)+'-hw','z3h');a(r,b4,XW,yW(k)+'-hw','z4s');a(r,b3,XW,yW(k)+'-hw','z3s')
a(289,157,XW,YN,'zBed');a(438.5,207,XW,'-137.05+d','zBed');a(289,250.5,XW,YN,'z4s');a(438.5,430,XW,'-137.05+d',48,'u');a(289,400,XW,YN,48,'u')
a(405,354,XW,yW(3),'zAc');a(367,348,XW,yW(2),'zAc');a(422,431,XW,yW(3)+'-ha','zAs');a(384,428,XW,yW(2)+'-ha','zAs');a(392.5,429,XW,yW(3)+'+ha','zAs')
for k,(r4,h4,b4,r3,h3,b3) in {1:(263.7,219,258,262,290,327),2:(231,240,275,230,305,341),3:(203,255,289,202,317,351),4:(178,268,302,177,328,360.5)}.items():
    a(r4,h4,f'{S[k]}-hw',YN,'z4h');a(r4,b4,f'{S[k]}-hw',YN,'z4s','uv',.5);a(r3,h3,f'{S[k]}-hw',YN,'z3h','uv',.6);a(r3,b3,f'{S[k]}-hw',YN,'z3s','uv',.6)
for n,(r4,h4,b4) in {'n5':(152,281,307),'n6':(131,297,317),'n7':(111.8,308,327),'n8':(94,318,334.5),'n9':(78.3,328,343)}.items():
    a(r4,h4,f'{n}-hw',YN,'z4h');a(r4,b4,f'{n}-hw',YN,'z4s','uv',.5)
for x,r4,h4 in ((-72.0,62.5,336),(-67.8,49.7,342),(-63.5,37.6,347.5),(-59.2,28.5,353)): a(r4,h4,f'{x}-hw',YN,'z4h')
for n,(l,r,yy) in {'c1':(151,161,345),'c2':(128.3,140.5,350),'c3':(109,119,360),'c4':(90.5,100,365)}.items():
    a((l+r)/2,yy,n,'-120.92+cd',57,'u')
a(452,199,'-117.73-cp','-137.05-cp','zFa');a(287,137,'-117.73-cp','-120.92+cp','zFa');a(11,328,'-55+cp','-120.92+cp','zFa');a(287,130.5,'-117.73-cp','-120.92+cp','zCt')
un=dict(d=.3,sW=4.3,hw=.65,z4h=62.6,z4s=60.1,z3h=57.5,z3s=54.9,zBed=66,zAc=53.8,zAs=47.7,ha=1.6,zFa=67.3,zCt=67.8,n5=-95.6,n6=-91,n7=-86.4,n8=-81.8,n9=-77.2,c1=-98.4,c2=-93.6,c3=-88.8,c4=-84,cd=0.,cp=.9)
N=list(un); code={}
def ev(e,U):
    if not isinstance(e,str): return e
    if e not in code: code[e]=compile(e,'p','eval')
    return eval(code[e],{},U)
def proj(Q,c):
    q=(np.array(Q,float)-c[:3])@V.basis(c[3],c[4],c[5]).T; return np.stack([q[:,0]/q[:,2]*c[6]+c[7],q[:,1]/q[:,2]*c[6]+c[8]],1)
prior=dict(d=(.3,10),z4s=(60.1,3),cp=(.9,10),cd=(0.,3))
def f(x,full=False):
    c=x[:9]; U=dict(zip(N,x[9:])); q=proj([[ev(p[2],U),ev(p[3],U),ev(p[4],U)] for p in P],c); r=[];T=[]
    for p,b in zip(P,q): e=((b[0]-p[0])*p[6] if 'u' in p[5] else 0,(b[1]-p[1])*p[6] if 'v' in p[5] else 0); r+=e; T.append((p,e))
    for n,(v,w) in prior.items(): r.append((U[n]-v)*w)
    r+=[(c[7]-233)*.05,c[5]*2,(c[2]-40.7)*4,(c[4])*.3]
    return T if full else np.array(r)
x0=[-150,-92,40.7,-42,3,0,600,233,420]+[un[n] for n in N]
if __name__=='__main__':
    o=least_squares(f,x0,loss='soft_l1',f_scale=1.,x_scale='jac',max_nfev=800); print(o.cost,'cam',np.round(o.x[:9],2).tolist()); print({n:round(float(v),2) for n,v in zip(N,o.x[9:])})
    T=f(o.x,True); print('med',np.median([math.hypot(*t[1]) for t in T])); [print(' off',p,np.round(e,1)) for p,e in T if math.hypot(*e)>1.6]
    json.dump(o.x.tolist(),open('old.json','w'))
