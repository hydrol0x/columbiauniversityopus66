import struct,numpy as np
d=open('/home/user/columbiauniversityopus66/assets/world/ground.bin','rb').read(); p=4; n=struct.unpack_from('<i',d)[0]; G={}
for _ in range(n):
    L=d[p]; nm=d[p+1:p+1+L].decode(); p+=1+L; t=struct.unpack_from('<i',d,p)[0]; p+=4; G[nm]=np.frombuffer(d,'<f4',t*9,p).reshape(-1,3,3); p+=t*36
def z(x,y):
    r=[]
    for nm,T in G.items():
        a,b,c=T[:,0],T[:,1],T[:,2]; A=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]); ok=np.abs(A)>1e-9; A=np.where(ok,A,1)
        u=((b[:,0]-x)*(c[:,1]-y)-(b[:,1]-y)*(c[:,0]-x))/A; v=((c[:,0]-x)*(a[:,1]-y)-(c[:,1]-y)*(a[:,0]-x))/A; w=1-u-v; m=ok&(u>-1e-4)&(v>-1e-4)&(w>-1e-4)
        for i in np.where(m)[0]: r.append((round(float(u[i]*a[i,2]+v[i]*b[i,2]+w[i]*c[i,2]),2),nm))
    return sorted(r,reverse=True)
if __name__=='__main__':
    for y in (-187,-190,-193,-195.5,-200,-206,-212,-225,-240):
        print(y,[ (x,)+ (z(x,y)[0] if z(x,y) else ()) for x in (-119,-112,-105,-98,-90,-80,-70,-60,-54,-53,-50,-45,-40,-32,-25)])
