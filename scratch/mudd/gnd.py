import struct,numpy as np,sys
d=open('assets/world/ground.bin','rb').read(); p=0
def I():
    global p; v=struct.unpack_from('<i',d,p)[0]; p+=4; return v
def S():
    global p
    n=d[p]; p+=1
    s=d[p:p+n].decode(); p+=n; return s
try:
    n=I(); G={}
    for k in range(n):
        s=S(); t=I(); G[s]=np.frombuffer(d,'<f4',t*9,p).reshape(-1,3,3); p+=t*36
except Exception as e: print('ERR',e,p,d[:40]); raise
def at(x,y):
    r=[]
    for s,T in G.items():
        a,b,c=T[:,0],T[:,1],T[:,2]; A=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]); A=np.where(abs(A)<1e-9,1e9,A)
        u=((b[:,0]-x)*(c[:,1]-y)-(b[:,1]-y)*(c[:,0]-x))/A; v=((c[:,0]-x)*(a[:,1]-y)-(c[:,1]-y)*(a[:,0]-x))/A; w=1-u-v
        for i in np.where((u>-1e-4)&(v>-1e-4)&(w>-1e-4))[0]: r.append((s,round(float(u[i]*a[i,2]+v[i]*b[i,2]+w[i]*c[i,2]),2)))
    return r
if __name__=='__main__':
    for x in (-30,-24,-10,10,24,29,34,45,60,90,110,113,115,117.5,119,121,124,127):
        print(x,[(y,at(x,y)) for y in (196,197,198,199,200,201,203,205,207)])
    print()
    for y in (128,135,140,150,160,170,175,185,194):
        print(y,[(x,at(x,y)) for x in (85,95,100,112,115,117.5,118.5,119,120,122,124,126)])
