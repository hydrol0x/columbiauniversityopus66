import sys,re,ast; ids='27 28 29 30 36 39 61 59 44 45 41 14 8 0 57 58'.split(); sys.argv=['fit','m4']+ids; exec(open('/tmp/claude-0/s/948675706019/scratchpad/skyphoto/fit.py').read().split("def model")[0])
t=open(cm.S+'skyphoto/f2.txt').readline(); a,b=re.findall(r'\[.*?\]',t); E=np.array(ast.literal_eval(b)); X=[]
for p in P:
    z=cm.load(p['i'],'m4')[0]; l=np.clip(z['on'].astype(np.float32)@LUM,1e-4,60); H,W=l.shape; yy,xx=np.mgrid[0:H,0:W]; w=np.exp(-3*(((xx+.5)/W-.5)**2+(.58-(yy+.5)/H)**2)); u=np.ones_like(l)
    f=lambda q,w:np.log2((l**q*w).sum()/w.sum())/q
    low=u.copy(); low[:H//2]=.3
    X.append([p['lm'],f(.5,w),f(1,w),f(.5,u),f(1,u),f(2,w),f(1,low),f(.5,low)])
X=np.array(X); want=E+X[:,0]      # absolute log2 key each photograph asks for
n=['log','rt w','1 w','rt u','1 u','2 w','1 low','rt low']
for k in range(8): d=want-X[:,k]; print('%-6s off %.2f sd %.2f mad %.2f'%(n[k],np.median(d),d.std(),np.median(abs(d-np.median(d)))),np.round(d-np.median(d),1))
for a,b in ((1,5),(1,2),(1,6),(7,6),(3,4)):
    for k in (.3,.5,.7,1): c=X[:,a]+k*(X[:,b]-X[:,a]); d=want-c; print(n[a],n[b],k,'sd %.2f mad %.2f'%(d.std(),np.median(abs(d-np.median(d)))),np.round(d-np.median(d),1))
