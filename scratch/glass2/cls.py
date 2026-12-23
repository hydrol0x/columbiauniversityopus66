# cls.py VARIANT... : display-linear colour of shade / pale shade / bare pane, mirroring sky (rows 6+) or Pupin (cols 17-20, rows 1-4), film against variants, tour:526 and 504
import sys,re,numpy as np,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/glass2'); A=sys.argv[1:]; sys.argv=[sys.argv[0]]
import stat_ as T
src=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a769e9501d16d1a15/src/b_noco.cpp').read(); O=re.findall(r'"([sA-J0-9]{21})"',src)[:14]; P=T.pm
def go(r,sh):
    if sh: r=np.roll(r,int(.55*P),0)
    l=r[...,::-1].astype(float)/255; l=np.where(l<.04045,l/12.92,((l+.055)/1.055)**2.4); C={}
    for i in range(14):
        for k in range(21):
            c=O[i][k]; a=T.c0+T.pe*(k-1) if k else 0; b=T.c0+T.pe*k; op=(ord(c)-48)/10 if c<'A' else (ord(c)-65)/10 if c!='s' else 1
            def q(z0,z1): y0=int((14*T.TH-(i+z1)*T.TH)*P); y1=int((14*T.TH-(i+z0)*T.TH)*P); return np.median(l[y0:y1,int((a+.3)*P):int((b-.3)*P)].reshape(-1,3),0)
            reg='sky' if i>=6 else 'Pup' if (k>=19 and i in(2,3,4)) or (k>=9 and i==1) or (k>=8 and i==2) else None
            if reg is None: continue
            if op<.55: C.setdefault(('pale' if 'A'<=c<='J' else 'shade',reg),[]).append(q(op+.12,.86))
            if .25<op<.95: C.setdefault(('dark',reg),[]).append(q(.10,op-.08))
    return {k:(np.median(np.array(v),0),len(v)) for k,v in C.items()}
f=go(T.rect(T.F.film(*T.F.view('tour:526')),'tour:526',3840),1); V=[go(T.rect(cv2.imread(T.S+v+'/tour_0526.png'),'tour:526',1920),0) for v in A]
for k in sorted(f): print('%-6s %s n%3d'%(*k,f[k][1]),'film',f[k][0].round(3),*[f'{v}'+str(x[k][0].round(3)) for v,x in zip(A,V) if k in x])
