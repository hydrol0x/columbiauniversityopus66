import struct,sys,math,numpy as np
def load(p='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a45786a44b843a08b/assets/world/buildings.bin'):
    d=open(p,'rb').read(); o=0; n,=struct.unpack_from('<i',d,o); o+=4; B={}
    for _ in range(n):
        b,y,lv,z0,z1,cx,cy=struct.unpack_from('<iiiffff',d,o); o+=28; s=[]
        for k in range(4): L=d[o]; s.append(d[o+1:o+1+L].decode('utf8','ignore')); o+=1+L
        ns,=struct.unpack_from('<i',d,o); o+=4; surf=[]
        for k in range(ns):
            t=chr(d[o]); m=d[o+1]; o+=2; q=np.frombuffer(d,'<i2',m*3,o).reshape(-1,3)/100+[cx,cy,z0]; o+=m*6; surf.append((t,q))
        B.setdefault(b,[]).append(dict(bin=b,year=y,lv=lv,z0=z0,z1=z1,name=s[0],mat=s[1],sty=s[2],typ=s[3],surf=surf))
    return B
def faces(b):
    r=[]
    for t,q in b['surf']:
        if t!='W': continue
        n=sum(np.cross(q[i],q[(i+1)%len(q)]) for i in range(len(q))); n=n/np.linalg.norm(n); T=np.array([-n[1],n[0]]); u=q[:,:2]@T; r.append((round(math.degrees(math.atan2(n[1],n[0]))),round(float(q[:,0].mean()),1),round(float(q[:,1].mean()),1),round(float(u.max()-u.min()),1),round(float(q[:,2].min()),1),round(float(q[:,2].max()),1)))
    return sorted(r,key=lambda f:-f[3])
if __name__=='__main__':
    B=load()
    for a in sys.argv[1:]:
        for b in B[int(a)]:
            print(a,b['year'],b['lv'],b['name'],b['mat'],b['sty'],b['typ'],'z',round(b['z0'],1),round(b['z1'],1)); 
            for f in faces(b):
                if f[3]>2: print('   n%4d  at %.1f %.1f len %.1f z %.1f..%.1f'%f)
            for t,q in b['surf']:
                if t=='R': 
                    x=q[:,0];y=q[:,1]; print('   roof z %.1f..%.1f area %.0f  x %.0f..%.0f y %.0f..%.0f'%(q[:,2].min(),q[:,2].max(),abs((x*np.roll(y,-1)-y*np.roll(x,-1)).sum()/2),x.min(),x.max(),y.min(),y.max()))
