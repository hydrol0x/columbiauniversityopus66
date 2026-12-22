import collections
s=open('/tmp/claude-0/s/948675706019/scratchpad/low4k/slit.py').read(); s=s[:s.index('# plan')]; exec(s)
n,=struct.unpack_from('<i',d,p); F=np.frombuffer(d,'<f4',n*8,p+4).reshape(-1,8); print('cooked kerb faces',n)
kf=set()
for q in F:
    a=(round(q[0]*200),round(q[1]*200)); b=(round(q[4]*200),round(q[5]*200)); kf.add((min(a,b),max(a,b)))
E={}
for k,T in G.items():
    if k in('paint','crosswalk','median','yard','parkgrass','parkpath'): continue
    T=T[(T[:,0,0]>-135)&(T[:,0,0]<235)&(T[:,0,1]>-275)&(T[:,0,1]<215)]
    for t in T.tolist():
        for i in range(3):
            A=t[i];B=t[(i+1)%3]; a=(round(A[0]*200),round(A[1]*200)); b=(round(B[0]*200),round(B[1]*200))
            if a==b: continue
            if a>b: a,b,A,B=b,a,B,A
            E.setdefault((a,b),[]).append((k,A[2],B[2]))
C=collections.Counter(); L=collections.Counter(); K=collections.Counter(); ex={}
for e,v in E.items():
    if len(v)<2: continue
    dz=max(max(x[1] for x in v)-min(x[1] for x in v),max(x[2] for x in v)-min(x[2] for x in v))
    if dz>.035:
        nm='/'.join(sorted({x[0] for x in v})); l=((e[0][0]-e[1][0])**2+(e[0][1]-e[1][1])**2)**.5/200; C[nm]+=1; L[nm]+=l; K[nm]+=l*(e in kf); ex.setdefault(nm,[]).append((e[0][0]/200,e[0][1]/200,round(dz,2)))
for nm,l in L.most_common(25): print(nm,C[nm],round(l,1),'m, with cooked face',round(K[nm],1),ex[nm][:3])
