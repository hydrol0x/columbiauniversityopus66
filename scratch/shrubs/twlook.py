# twlook.py OUT cols name...: tiles lit softly from above-left on a grey ground, straight from the picture files
import sys,cv2,numpy as np
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0fdb3174ee1dd13a/'; sys.argv,a=['x'],sys.argv; exec(open(R+'tools/cook_twigs.py').read().split('if __name__')[0].replace('os.path.abspath(__file__)','R+"tools/x"')); o,cols=a[1],int(a[2]); T=[]
for q in a[3:]:
    for name,t in SETS.items():
        if q in t:
            i=t.index(q); y,x=(i>>1)*512,(i&1)*512; c=cv2.imread(f'{R}assets/textures/{name}.png',-1)[y:y+512,x:x+512].astype(np.float32)/255; n=cv2.imread(f'{R}assets/textures/leaf{int(name[4:6])+4}{name[6:]}_n.png',-1)[y:y+512,x:x+512,2::-1].astype(np.float32)/255
            v=n[...,:2]*2-1; z=np.sqrt(np.clip(1-(v**2).sum(-1),.02,1)); l=np.array([-.35,.65,.67]); d=np.clip(v[...,0]*l[0]+v[...,1]*l[1]+z*l[2],0,1); h=np.array([-.19,.36,.91]); s=np.clip(v[...,0]*h[0]+v[...,1]*h[1]+z*h[2],0,1)**(2/np.maximum(n[...,2],.1)**4); g=(c[...,:3]**2.2*(.45+.9*d)[...,None]+.05*(s/np.maximum(n[...,2],.1)**2)[...,None]); al=c[...,3:]; T.append(np.clip((g*al+.12*(1-al))**(1/2.2)*1.35*255,0,255).astype(np.uint8))
while len(T)%cols: T.append(np.zeros_like(T[0]))
cv2.imwrite(o,np.vstack([np.hstack(T[k:k+cols]) for k in range(0,len(T),cols)]))
