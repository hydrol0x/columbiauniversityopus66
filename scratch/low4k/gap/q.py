import numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/low4k/gap/'
a=np.fromfile(S+'low.bin','<f4').reshape(-1,10); t=a[:,9].view('<i4').copy() if 0 else np.frombuffer(a[:,9].tobytes(),'<i4'); n=['static']+open(S+'low.bin.names').read().split('\n')
P=a[:,:9].reshape(-1,3,3)
def near(p,r):
    lo=P.min(1)-r; hi=P.max(1)+r; m=((p>=lo)&(p<=hi)).all(1); 
    for i in np.where(m)[0]:
        A,B,C=P[i]; N=np.cross(B-A,C-A); L=np.linalg.norm(N); 
        if L<1e-9: continue
        N/=L; d=abs(np.dot(p-A,N))
        # barycentric inside test
        if d>r: continue
        q=p-N*np.dot(p-A,N); s=[np.dot(np.cross(b-a_,q-a_),N) for a_,b in ((A,B),(B,C),(C,A))]
        if min(s)<-1e-3: continue
        print(n[t[i]>>8],t[i]&255,'n',N.round(2),'d %.4f'%d,P[i].round(2).tolist())
for q in sys.argv[1:]: v=np.array([float(x) for x in q.split(',')]); print('==',q); near(v,.02)
