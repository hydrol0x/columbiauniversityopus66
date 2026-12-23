import sys,re,numpy as np,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/glass2'); A=sys.argv[1:]; sys.argv=[sys.argv[0]]
import stat_ as T
src=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a769e9501d16d1a15/src/b_noco.cpp').read(); O=re.findall(r'"([sA-J0-9]{21})"',src)[:14]; P=T.pm; q='kid:938'
lin=lambda c: np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def band(im,W,dz):
    f,s=T.F.view(q); T.F.size(W,W*9//16); uv,_=T.F.v.project(np.array([(-97.31,y,59.08+dz) for y in np.arange(150,170,1.)]),T.F.cam(f,s)); return np.median([lin(im[int(v),int(u),::-1]/255.) for u,v in uv if 0<u<W and 0<v<W*9//16],0)
f=T.F.film(*T.F.view(q)); r=T.rect(f,q,3840); l=lin(r[...,::-1]/255.)
# film: all pane parts by k-means of brightness inside the sky part (rows 3-7, col 5-15)
c=T.cells(np.roll(r,int(.5*P),0).astype(np.uint8)); b=band(f,3840,.3); print('film band',b.round(3))
L=[]; 
for i in range(3,7):
    for k in range(5,15):
        for p,(z0,z1) in enumerate(((.68,.86),(.10,.28))):
            y0=int((14*T.TH-(i+z1)*T.TH-.5)*P); y1=int((14*T.TH-(i+z0)*T.TH-.5)*P); x0=int((T.c0+T.pe*(k-1)+.3)*P); L.append(np.median(l[y0:y1,x0:x0+int(1.05*P)].reshape(-1,3),0))
L=np.array(L); g=L[:,1]; o=np.argsort(g); print('film  dark 20%%'.replace('%%','%'),(L[o[:16]].mean(0)/b).round(2),' middle',(L[o[32:48]].mean(0)/b).round(2),' top 20%',(L[o[-16:]].mean(0)/b).round(2))
for v in A:
    im=cv2.imread(T.S+v); r=T.rect(im,q,1920); l=lin(r[...,::-1]/255.); b=band(im,1920,0); C={}
    for i in range(3,7):
        for k in range(5,19):
            ch=O[i][k]; op=(ord(ch)-48)/10 if ch<'A' else (ord(ch)-65)/10; x0=int((T.c0+T.pe*(k-1)+.3)*P)
            def z(a,bb): return np.median(l[int((14*T.TH-(i+bb)*T.TH)*P):int((14*T.TH-(i+a)*T.TH)*P),x0:x0+int(1.05*P)].reshape(-1,3),0)
            if op<.55: C.setdefault('pale' if ch>='A' else 'shade',[]).append(z(op+.12,.86))
            if op>.25: C.setdefault('dark',[]).append(z(.1,op-.08))
    print(v.split('/')[-1],'band',b.round(3),*[f'{k} {(np.median(np.array(x),0)/b).round(2)}' for k,x in C.items()])
