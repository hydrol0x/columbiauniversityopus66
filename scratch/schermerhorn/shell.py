import struct,numpy as np,pickle
S='/tmp/claude-0/s/948675706019/scratchpad'
f=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a6f2d64f811faa264/assets/world/buildings.bin','rb'); n,=struct.unpack('<i',f.read(4)); B={}
def s(): return f.read(f.read(1)[0]).decode()
for i in range(n):
    b,y,l,z0,z1,cx,cy=struct.unpack('<iiiffff',f.read(28)); nm=[s() for _ in range(4)]; m,=struct.unpack('<i',f.read(4)); sf=[]
    for j in range(m):
        t,k=struct.unpack('<cB',f.read(2)); q=np.frombuffer(f.read(6*k),np.int16).reshape(-1,3)/100+[cx,cy,z0]; sf.append((t.decode(),q))
    B[b]=(z0,z1,nm,sf) if b not in B else B[b]
pickle.dump({k:B[k] for k in (1084461,1084463,1084459,1084460,1084470) if k in B},open(S+'/schermerhorn/shell.pkl','wb'))
from PIL import Image,ImageDraw
W=Image.new('RGB',(1500,1500),'white'); d=ImageDraw.Draw(W); k=21; ox,oy=50,70
P=lambda x,y:((x-ox)*k,1500-(y-oy)*k)
for b,c in ((1084461,'red'),(1084463,'blue')):
    for t,q in B[b][3]:
        if t=='W':
            lo,hi=q[:,2].min(),q[:,2].max(); a=q[:,:2]; i=np.argmax(((a-a[0])**2).sum(1)); L=np.hypot(*(a[i]-a[0]))
            print(b,'W',a[0].round(2),a[i].round(2),'z',lo.round(1),hi.round(1),'len',L.round(1)); d.line([P(*a[0]),P(*a[i])],fill=c,width=2)
        else:
            print(b,t,len(q),'z',q[:,2].min().round(1),q[:,2].max().round(1),'x',q[:,0].min().round(1),q[:,0].max().round(1),'y',q[:,1].min().round(1),q[:,1].max().round(1))
            if t=='R': d.polygon([P(*p[:2]) for p in q],outline='gray'); d.text(P(*q[:,:2].mean(0)),f'{q[:,2].min():.1f}-{q[:,2].max():.1f}',fill='black')
W.save(S+'/schermerhorn/shell.png')
