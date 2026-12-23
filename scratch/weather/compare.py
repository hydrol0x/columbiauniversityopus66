"""here: compare.py PLACES OUT [OUT2]: spreads of L a b, film | OUT | OUT2, broad 5-25 cm, medium 1-5 cm, fine below 1 cm; sheet OUTlast/sheet.jpg (film | first | last)"""
import sys,os,cv2,numpy as np,re
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); os.chdir('/home/user/columbiauniversityopus66/.claude/worktrees/agent-abe7721b2ac920149'); import film as F; v=F.v
P=[l.split() for l in open(sys.argv[1]) if l.strip() and l[0]!='#']; O=sys.argv[2:]
src=open(S+'weather/score8.py').read(); i=src.index('names=['); j=src.index('rows=[]'); exec(src[i:j].replace('open(v.R+','open(os.getcwd()+'))
inv={k:n[2:] for n,k in E}; R=[]; T=[]
for p in P:
    f,s=F.view(p[1]); F.size(3840,2160); U,V,w,h=map(int,p[2:6]); x,y=max(0,U-w//2),max(0,V-h//2); a=F.film(f,s)[y:y+h,x:x+w]; g=v.focal(F.cam(f,s)[5]); L=[]; pic=[a]; only={ID['M_'+n] for n in p[6].split(',')} if len(p)>6 else STONE
    for o in O:
        z=np.load(f'{o}/{p[0]}.npz'); b=cv2.imread(f'{o}/{p[0]}.png'); idm=z['id']; m=np.isin(idm,list(only)); m=cv2.erode(m.astype(np.uint8),np.ones((9,9)))>0; m[:3]=m[-3:]=False; m[:,:3]=m[:,-3:]=False; ppm=g/np.median(z['z'][m])
        if not L: L.append((bands(lab(a,m),m,ppm),lab(a,m)[m].mean(0)))
        L.append((bands(lab(b,m),m,ppm),lab(b,m)[m].mean(0))); pic.append(b)
    ids,c=np.unique(idm[m],return_counts=True); R.append((p[0],ppm,inv[ids[c.argmax()]],L)); T.append((p[0],pic))
print('%-10s %5s %-12s| broad L a b, film%s'%('place','px/m','material','| ours'*len(O)),'| medium | fine')
for n,ppm,mm,L in R: print('%-10s %5.0f %-12s'%(n,ppm,mm[:12])+' || '.join(' | '.join(' '.join('%4.2f'%q for q in l[0][k]) for l in L) for k in range(3)))
for c in range(len(O)):
    q=lambda k,j:np.exp(np.mean([np.log(max(1e-3,r[3][c+1][0][k][j])/max(1e-3,r[3][0][0][k][j])) for r in R])); print('ours/film',O[c].split('/')[-1],' || '.join(' '.join('%.2f'%q(k,j) for j in range(3)) for k in range(3)),' mean |log2| %.2f'%np.mean([abs(np.log2(max(1e-3,r[3][c+1][0][k][j])/max(1e-3,r[3][0][0][k][j]))) for r in R for k in range(3) for j in range(3)]))
G=[]
for n,pic in T:
    if len(pic)>3: pic=[pic[0],pic[1],pic[-1]]
    h,w=pic[0].shape[:2]; k=min(900/w,520/h); pic=[cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) for i in pic]; g=np.zeros((pic[0].shape[0]+6,906*len(pic),3),'u1')
    for q,i in enumerate(pic): g[:i.shape[0],q*906:q*906+i.shape[1]]=i
    cv2.putText(g,n,(6,24),0,.8,(0,255,255),2); G.append(g)
cv2.imwrite(O[-1]+'/sheet.jpg',np.vstack(G),[1,90]); print(O[-1]+'/sheet.jpg',np.vstack(G).shape)
