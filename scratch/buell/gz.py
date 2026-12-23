import struct,numpy as np,json,sys
d=open('/home/user/columbiauniversityopus66/assets/world/ground.bin','rb').read(); n=struct.unpack('<i',d[:4])[0]; p=4; T=[]; N=[]
for _ in range(n):
    for fmt in ('B','H','i'):
        pass
    L=d[p]; nm=d[p+1:p+1+L]; q=p+1+L
    try: nm.decode(); ok=nm.isalnum()
    except: ok=False
    if not ok: L=struct.unpack('<H',d[p:p+2])[0]; nm=d[p+2:p+2+L]; q=p+2+L
    t=struct.unpack('<i',d[q:q+4])[0]; q+=4; a=np.frombuffer(d,'<f4',t*9,q).reshape(-1,3,3); p=q+t*36
    m=(a[...,0].min(1)<110)&(a[...,0].max(1)>5)&(a[...,1].min(1)<5)&(a[...,1].max(1)>-80); T.append(a[m]); N+=[nm.decode()]*int(m.sum())
T=np.concatenate(T)
def gz(x,y):
    best=None
    a,b,c=T[:,0],T[:,1],T[:,2]; D=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]); D=np.where(abs(D)<1e-9,1e-9,D); u=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/D; v=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/D; w=1-u-v; k=np.where((u>-1e-4)&(v>-1e-4)&(w>-1e-4))[0]
    return [(N[i],round(float(u[i]*a[i,2]+v[i]*b[i,2]+w[i]*c[i,2]),2)) for i in k]
if __name__=='__main__':
    P=json.load(open('poses_b.json')); G={}
    for k,c in P.items(): r=gz(c[0],c[1]); print(k,c[:3],r); G[k]=max(z for _,z in r) if r else 46.2
    json.dump(G,open('gz.json','w'))
    for q in ((46,-33),(47.5,-40),(52,-43),(58,-44),(65,-43),(68.5,-39),(71,-33),(68,-26),(64,-24),(58,-22),(56,-22),(51,-24),(47.5,-26)): print(q,gz(*q))
