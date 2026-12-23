# one camera, one exposure rule: photographs may differ from it only at a price
import sys; D=sys.argv[1]; ids='27 28 29 30 36 39 61 59 44 45 41 14 8 0 57 58'.split(); pen=float(sys.argv[2]); sys.argv=['fit',D]+ids; exec(open('/tmp/claude-0/s/948675706019/scratchpad/skyphoto/fit.py').read().split("def model")[0])
LAWN=np.array([1.137,.848,1.033]) if D=='m4' else 1.
for p in P:
    z,o,ph,m,q,dep=cm.load(p['i'],D); l=np.clip(z['on'].astype(np.float32)@LUM,1e-4,60); H,W=l.shape; yy,xx=np.mgrid[0:H,0:W]; w=np.exp(-3*(((xx+.5)/W-.5)**2+(.58-(yy+.5)/H)**2)); p['ln']=2*np.log2((np.sqrt(l)*w).sum()/w.sum())
def model(th,full=False):
    s,h,sat,ch,cl,kw,ks,sr,sg,sb,k2,e0=th[:12]; E=th[12:]; tot=0; out=[]
    for pi,p in enumerate(P):
        k=np.clip((p['el']-8)/17,0,1); wb=p['white']**(kw+(k2-kw)*k); pv=p['ln']+e0
        for r in p['R']:
            c=(r['c'] if r['sky'] else r['c']-r['o']+r['o']*p['nt']**ks)*wb
            if r['sky']: c=c*np.array([sr,sg,sb])
            elif r['n'].startswith('LAWN'): c=c*LAWN
            x=r['b']-pv; x=np.where(x>0,(ch-1)*x,(cl-1)*x); ev=np.exp2(E[pi]-pv+x)[:,None]*.18; d=show(c,ev,(s,h,0,sat)); lab=np.median(cv2.cvtColor(d.astype(np.float32).reshape(1,-1,3),cv2.COLOR_RGB2LAB)[0],0); e=lab-r['t']; 
            tot+=r['wl']*min(abs(e[0]),25)+r['wc']*min(np.hypot(e[1],e[2]),30)*.8; out.append((p['i'],r['n'],r['t'],lab))
    q=200*max(0,ch-1)+200*max(0,cl-1)+200*max(0,.35-ch)+200*max(0,.35-cl)+200*max(0,.3-s)+100*max(0,sat-1.6)+60*max(0,ks-.95)+200*max(0,-ks)+100*max(0,k2-1.6)+pen*np.abs(E).sum()
    return (tot+q,out) if full else tot+q
th=np.array([1.15,1.82,1.2,.7,.72,.97,.43,.605,.83,1.22,1.4,-.7]+[0.]*len(P))
for it in range(5): r=minimize(model,th,method='Powell',options=dict(maxiter=5,xtol=1e-3,ftol=1e-4)); th=r.x
print(round(r.fun,1),np.round(th[:12],4).tolist(),'E',np.round(th[12:],2).tolist())
t,out=model(th,True); dl=[];dc=[]
for i,n_,a,b in out:
    print('%3s %-16s photo L %5.1f C %5.1f h %3.0f | ours L %5.1f C %5.1f h %3.0f'%(i,n_,a[0],np.hypot(a[1],a[2]),np.degrees(np.arctan2(a[2],a[1]))%360,b[0],np.hypot(b[1],b[2]),np.degrees(np.arctan2(b[2],b[1]))%360))
for nm in ('sky','LIMESTONE sun','LIMESTONE shade','LAWN sun','LAWN shade'):
    q=[(abs(a[0]-b[0]),abs(np.hypot(*a[1:])-np.hypot(*b[1:]))) for i,n_,a,b in out if n_.startswith(nm)]; print('median error',nm,'L %.1f C %.1f of %d'%(*np.median(np.array(q),0),len(q)))
