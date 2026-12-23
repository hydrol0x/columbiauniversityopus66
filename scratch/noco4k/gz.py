import struct,numpy as np,sys
d=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa6c62d1c9f004472/assets/world/ground.bin','rb').read(); p=0
def i32():
    global p; r=struct.unpack_from('<i',d,p)[0]; p+=4; return r
def s():
    global p; n=d[p]; p+=1; r=d[p:p+n].decode(); p+=n; return r
n=i32(); G={}
for k in range(n):
    nm=s(); t=i32(); G[nm]=np.frombuffer(d,np.float32,t*9,p).reshape(-1,3,3); p+=t*36
def z(x,y):
    o=[]
    for nm,a in G.items():
        A=a[:,0,:2];B=a[:,1,:2];C=a[:,2,:2];q=np.array([x,y])
        e=lambda P,Q:(Q[:,0]-P[:,0])*(q[1]-P[:,1])-(Q[:,1]-P[:,1])*(q[0]-P[:,0])
        u,v,w=e(A,B),e(B,C),e(C,A); m=((u>=0)&(v>=0)&(w>=0))|((u<=0)&(v<=0)&(w<=0))
        for i in np.where(m)[0]:
            ar=u[i]+v[i]+w[i]
            if abs(ar)>1e-6: o.append(nm+' %.2f'%((a[i,2,2]*u[i]+a[i,0,2]*v[i]+a[i,1,2]*w[i])/ar))
    return o
if __name__=='__main__':
    for x in (-97,-94.5,-92,-88):
        for y in (134,138,142,150,170,180,184,188,192,196,199,202,206): print(x,y,z(x,y))
    for y in (130,137,141,150,165,180,190,198,202): print(-120,y,z(-120,y), -125, z(-125,y))
    for x in (-117,-110,-102,-98): print(x,201,z(x,201),204,z(x,204))
