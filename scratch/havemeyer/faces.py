import struct,sys,numpy as np
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a148f8dad9e26a8b2'
def load(bins,path=W+'/assets/world/buildings.bin'):
    d=open(path,'rb').read(); o=4; n=struct.unpack_from('<i',d,0)[0]; R={}
    for _ in range(n):
        b,y,lv,z0,z1,cx,cy=struct.unpack_from('<iiiffff',d,o); o+=28; S=[]
        for _ in range(4): l=d[o]; S.append(d[o+1:o+1+l].decode()); o+=1+l
        k=struct.unpack_from('<i',d,o)[0]; o+=4; sf=[]
        for _ in range(k):
            t=chr(d[o]); m=d[o+1]; o+=2; a=np.frombuffer(d,np.int16,m*3,o).reshape(-1,3)/100.; o+=m*6; sf.append((t,a+[cx,cy,z0]))
        if b in bins: R[b]=dict(z0=z0,z1=z1,name=S[0],surf=sf)
    return R
if __name__=='__main__':
    for b,B in load({1084468,1084469}).items():
        print('=====',b,B['name'],B['z0'],B['z1'],len(B['surf']))
        for t,p in B['surf']:
            if t=='R': print('R',' '.join('(%.1f %.1f %.2f)'%tuple(q) for q in p[:12]), len(p))
        for t,p in B['surf']:
            if t=='W':
                a=p[:,:2]; i=np.argmax(((a[:,None]-a[None])**2).sum(-1)); u,v=divmod(i,len(a)); print('W (%.2f %.2f)-(%.2f %.2f) L%.2f z %.2f..%.2f'%(*a[u],*a[v],np.hypot(*(a[u]-a[v])),p[:,2].min(),p[:,2].max()))
