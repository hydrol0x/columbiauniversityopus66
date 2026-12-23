import numpy as np, collections, itertools
D=np.fromfile('mesh.bin','f4').reshape(-1,3,5); P=D[:,:,:3].astype(float); M=D[:,0,3].astype(int); C=D[:,0,4].astype(int)
n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(n,axis=1)/2; ok=A>4e-4; P,M,C,A,n=P[ok],M[ok],C[ok],A[ok],n[ok]/(2*A[ok])[:,None]
ax=np.abs(n).argmax(1); s=np.sign(n[np.arange(len(n)),ax]); n=n*s[:,None]; d=(n*P[:,0]).sum(1)
key=np.c_[np.round(n*50).astype(int),np.round(d/.003).astype(int)]; G=collections.defaultdict(list)
for i,k in enumerate(map(tuple,key)): G[k].append(i)
def clip(a,b):
    out=[tuple(p) for p in a]; e1=b[1]-b[0]; e2=b[2]-b[0]; ar=e1[0]*e2[1]-e1[1]*e2[0]; b=b if ar>0 else b[::-1]
    for k in range(3):
        p,q=b[k],b[(k+1)%3]; e=q-p; f=lambda x:e[0]*(x[1]-p[1])-e[1]*(x[0]-p[0]); o=out; out=[]
        for i in range(len(o)):
            u,v=o[i],o[(i+1)%len(o)]; fu,fv=f(u),f(v)
            if fu>=0: out.append(u)
            if fu*fv<0: t=fu/(fu-fv); out.append((u[0]+(v[0]-u[0])*t,u[1]+(v[1]-u[1])*t))
        if len(out)<3: return 0
    o=np.array(out); return abs(np.dot(o[:,0],np.roll(o[:,1],-1))-np.dot(o[:,1],np.roll(o[:,0],-1)))/2
import warnings; warnings.filterwarnings('ignore'); R=collections.defaultdict(lambda:[0,None,0])
for k,I in G.items():
    if len(I)<2: continue
    I=np.array(I); a=ax[I[0]]; o=[i for i in range(3) if i!=a]; Q=P[I][:,:,o]; lo=Q.min(1); hi=Q.max(1); od=np.argsort(lo[:,0])
    for ii,i in enumerate(od):
        for j in od[ii+1:]:
            if lo[j,0]>=hi[i,0]-1e-3: break
            if lo[j,1]>=hi[i,1]-1e-3 or hi[j,1]<=lo[i,1]+1e-3: continue
            if M[I[i]]==M[I[j]] and C[I[i]]==C[I[j]]: continue
            c=clip(Q[i],Q[j])
            if c>6e-4: r=R[(M[I[i]],M[I[j]],int(a),round(float(P[I[i]][:,2].mean())))]; r[0]+=c; r[1]=P[I[i]].mean(0).round(2); r[2]+=1
for k,v in sorted(R.items(),key=lambda x:-x[1][0])[:26]: print('mats',k[0],k[1],'axis','xyz'[k[2]],'area %.3f'%v[0],'n',v[2],'at',v[1])
print(len(R))
