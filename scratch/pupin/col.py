import sys,re,cv2,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/pupin/'; n=sys.argv[1]
t=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2fec38c7c6864e24/src/world.h').read(); names=[q for q in re.findall(r'M_[A-Z0-9_]+',re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',t),re.S).group(1)) if q!='M_LAYERS']
u=cv2.imread(S+'u_%s.png'%n).astype(float); r=cv2.imread(S+'r_%s.png'%n).astype(float); z=np.load(S+'z_%s.npy'%n); idm=np.load(S+'id_%s.npy'%n)[...,0].astype(int)-1
R={'509':[('Wpav',455,560,230,545),('main',600,900,190,520),('Epav',930,1120,120,480),('roofs',440,1120,80,240),('dome',705,785,95,140),('porch',660,890,510,570)],'522':[('all',60,1140,100,700)]}[n]
for nm,x0,x1,y0,y1 in R:
    for m in np.unique(idm[y0:y1,x0:x1]):
        k=np.zeros(z.shape,bool); k[y0:y1,x0:x1]=True; k&=(idm==m)&(z>0); 
        if k.sum()<150: continue
        e=cv2.erode(k.astype(np.uint8),np.ones((3,3)))>0
        if e.sum()>150: k=e
        a=u[k].mean(0)[::-1]; b=r[k].mean(0)[::-1]; print('%-6s %-14s %6d  foot %3d %3d %3d  render %3d %3d %3d  lin ratio %s'%(nm,names[m],k.sum(),*a,*b,' '.join('%.2f'%q for q in ((a/b)**2.2))))
