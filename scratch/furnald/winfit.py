import numpy as np, itertools
p=np.load('pts.npy'); X,Y,Z=p[:,0],p[:,1],p[:,2]
F=[(49.59,51.60),(52.62,54.53),(55.58,57.44),(58.74,60.50),(61.72,63.46)]
def data(A,d,sel):
    inz=np.zeros(len(Z),bool)
    for a,b in F: inz|=(Z>a+.04)&(Z<b-.12)
    m=sel&inz; return A[m&(abs(d)<.07)],A[m&(d<-.09)&(d>-.7)]
def loss(cs,w,B,R):
    h=w/2; ib=np.zeros(len(B)); ir=np.zeros(len(R))+9
    for c in cs: ib=np.maximum(ib,h-abs(B-c)); ir=np.minimum(ir,abs(R-c)-h)
    return np.minimum(np.maximum(ib,0),.3).sum()+np.minimum(np.maximum(ir,0),.3).sum()
def best(name,A,d,sel,pat,grid,w=1.13):
    B,R=data(A,d,sel); r=[]
    for g in itertools.product(*grid): r.append((loss(pat(*g),w,B,R),g))
    r.sort(key=lambda t:t[0]); print(name,'flush',len(B),'deep',len(R),[ (round(a,2),tuple(round(float(q),2) for q in g)) for a,g in r[:4]])
    return r
A=lambda a,b,s=.05: np.arange(a,b+1e-6,s)
w4=lambda c,a,b:(c-b,c-a,c+a,c+b); r7=lambda c,a,b,e:(c-e,c-b,c-a,c,c+a,c+b,c+e)
west=(X<-116.5)&(X>-119)
def show(name,r,pat,ref): print('   ref loss',ref)
B=best('W Nwing',Y,-117.79-X,west&(Y>-156.6)&(Y<-145),w4,(A(-151.4,-150),A(.7,1.4),A(3.3,4.3)))
B=best('W Swing',Y,-117.80-X,west&(Y>-186.6)&(Y<-175),w4,(A(-181.6,-180),A(.7,1.4),A(3.3,4.3)))
B=best('W mid',Y,-117.51-X,west&(Y>-174.7)&(Y<-156.8),r7,(A(-166.2,-165.4),A(2.5,3.2),A(4.6,5.5),A(7.4,8.3)))
B=best('E Nwing',Y,X+99.05,(X>-99.9)&(X<-98.4)&(Y>-156.6)&(Y<-145),w4,(A(-151.4,-150),A(.7,1.4),A(3.3,4.3)))
B=best('E Swing',Y,X+99.10,(X>-99.9)&(X<-98.4)&(Y>-186.6)&(Y<-175),w4,(A(-181.6,-180),A(.7,1.4),A(3.3,4.3)))
B=best('recess',Y,X+105.71,(X>-106.6)&(X<-105)&(Y>-174.7)&(Y<-156.8),r7,(A(-166.2,-165.4),A(2.5,3.2),A(4.6,5.5),A(7.4,8.3)))
w3=lambda a,b,c:(a,b,c)
B=best('N end',X,Y+144.85,(Y>-146)&(Y<-144)&(X>-117.8)&(X<-99),w3,(A(-112,-110.6),A(-109,-107.6),A(-106,-104.6)))
B=best('S end',X,-186.68-Y,(Y>-188)&(Y<-185.8)&(X>-117.8)&(X<-99),w3,(A(-112,-110.6),A(-109,-107.6),A(-106,-104.6)))
