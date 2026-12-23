import struct,numpy as np,collections
d=open('assets/world/riverpark.bin','rb').read(); p=4; S={}
for k in range(struct.unpack_from('<i',d,0)[0]):
    n=d[p]; nm=d[p+1:p+1+n].decode(); p+=1+n; nv=struct.unpack_from('<i',d,p)[0]; p+=4; v=np.frombuffer(d,np.float32,nv*3,p).reshape(-1,3); p+=nv*12; ni=struct.unpack_from('<i',d,p)[0]; p+=4; t=np.frombuffer(d,np.uint32,ni,p).reshape(-1,3); p+=ni*4; S[nm]=(v,t)
m=collections.defaultdict(list)
for n,(v,t) in S.items():
    for x,y,z in v: m[(round(x*100),round(y*100))].append((z,n))
c=collections.Counter(); ex={}
for k,l in m.items():
    a=min(l); b=max(l)
    if b[0]-a[0]>.03: c[tuple(sorted((a[1],b[1])))]+=1; ex.setdefault(tuple(sorted((a[1],b[1]))),[]).append((k[0]/100,k[1]/100,round(b[0]-a[0],2)))
for k,n in c.most_common(25): print(k,n,sorted(ex[k],key=lambda q:-q[2])[:3])
for n in ('rp_path','rp_cherry','rp_hex','road','rp_hwy','rp_gravel','rp_grass','rp_wood','rp_tennisg'):
    v,t=S[n]; a,b,q=v[t[:,0]].astype(float),v[t[:,1]].astype(float),v[t[:,2]].astype(float); N=np.cross(b-a,q-a); A=np.linalg.norm(N,axis=1)/2; s=np.hypot(N[:,0],N[:,1])/np.maximum(1e-9,np.abs(N[:,2])); w=A>.05; i=np.argsort(-s*w)[:4]; print(n,'slope p50 %.3f p95 %.3f p99 %.3f max %.2f'%(*np.percentile(s[w],[50,95,99]),s[w].max()),[tuple(np.round((a+b+q)[j]/3,1)) for j in i])
print('steep')
for n in ('road','rp_path','rp_cherry','rp_hwy','rp_hex'):
    v,t=S[n]; a,b,q=v[t[:,0]].astype(float),v[t[:,1]].astype(float),v[t[:,2]].astype(float); N=np.cross(b-a,q-a); A=np.linalg.norm(N,axis=1)/2; s=np.hypot(N[:,0],N[:,1])/np.maximum(1e-9,np.abs(N[:,2])); dz=np.max([a[:,2],b[:,2],q[:,2]],axis=0)-np.min([a[:,2],b[:,2],q[:,2]],axis=0); w=(s>.35)&(dz>.12); print(n,w.sum()); 
    for j in np.argsort(-dz*w)[:14]: print('   ',np.round(a[j],2),np.round(b[j],2),np.round(q[j],2),round(s[j],2),round(dz[j],2))
