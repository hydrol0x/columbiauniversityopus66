import struct,numpy as np,cv2,sys
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/assets/world/'
def ground():
    d=open(R+'ground.bin','rb').read(); p=0; n,=struct.unpack_from('<i',d,p); p+=4; G={}
    for k in range(n):
        L=d[p]; p+=1; nm=d[p:p+L].decode(); p+=L; t,=struct.unpack_from('<i',d,p); p+=4; G[nm]=np.frombuffer(d,'<f4',t*9,p).reshape(-1,3,3); p+=t*36
    return G
def blds():
    d=open(R+'buildings.bin','rb').read(); p=4; n,=struct.unpack_from('<i',d,0); B=[]
    for k in range(n):
        b=dict(zip(('bin','year','lv','z0','z1','cx','cy'),struct.unpack_from('<iiiffff',d,p))); p+=28
        for q in ('name','mat','sty','typ'): L=d[p]; b[q]=d[p+1:p+1+L].decode(); p+=1+L
        m,=struct.unpack_from('<i',d,p); p+=4; b['surf']=[]
        for i in range(m):
            t=chr(d[p]); c=d[p+1]; p+=2; a=np.frombuffer(d,'<i2',c*3,p).reshape(-1,3)*.01+[b['cx'],b['cy'],b['z0']]; p+=c*6; b['surf'].append((t,a))
        B.append(b)
    return B
if __name__=='__main__':
    G=ground(); x0,y0,x1,y1=95,-100,265,80
    for nm,a in G.items():
        c=a.mean(1); m=(c[:,0]>x0)&(c[:,0]<x1)&(c[:,1]>y0)&(c[:,1]<y1)
        if m.any(): print(nm,m.sum(),a[m][:,:,2].min().round(2),a[m][:,:,2].max().round(2))
    for b in blds():
        A=np.concatenate([s for t,s in b['surf']]); lo=A.min(0); hi=A.max(0)
        if hi[0]>95 and lo[0]<265 and hi[1]>-130 and lo[1]<110 and lo[0]>-50: print(b['bin'],b['name'],b['year'],b['lv'],b['mat'],lo.round(1),hi.round(1),len(b['surf']))
