import sys,glob; from cmp import *
sk={l.split()[0]:l.split()[1] for F in('A','B') for l in open(T+F+'.txt') if l.split()}
ns=sys.argv[1:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(T+'d/[0-9]*.dmp')); R_=[]; tot={}
for n in ns:
    if not os.path.exists(T+f'd/sky_{sk[n]}.dmp'): continue
    f=load(n); now=shade(f,sk[n]); fm=cv2.resize(film(n),(f.w,f.h)); g=np.isin(f.mat,list(MATS)); o=~g&(fm.max(-1)<250)&(now.max(-1)<250); gg=(np.median(lin(fm)[o]+1e-3,0)/np.median(lin(now)[o]+1e-3,0))
    l=lin(fm)/gg; q=lin(now); e=f.emit.mean(-1); m=f.mir.mean(-1); gl=f.mat==M['M_GLASS']
    for nm,k in(('mirror',gl&(m>1.5*e)),('room',gl&(e>1.5*m)),('even',gl&(e<1.5*m)&(m<1.5*e)),('curtain',f.mat==M['M_CURTAINWALL']),('litroom',f.mat==M['M_LITROOM'])):
        if k.sum()<300: continue
        r=(np.mean(l[k],0)/np.mean(q[k],0))[::-1]; r2=(np.median(l[k]+.002,0)/np.median(q[k]+.002,0))[::-1]; tot.setdefault((sk[n],nm),[]).append(np.r_[r,r2,k.sum()]); print(f'{n} {nm:8s} px {k.sum():6d} mean',r.round(2),'median',r2.round(2),' film',np.median(fm[k],0)[::-1].astype(int),'now',np.median(now[k],0)[::-1].astype(int),' HDR mir',np.median(f.mir[k],0).round(2),'em',np.median(f.emit[k],0).round(2))
for k,v in tot.items(): v=np.array(v); print(k,len(v),'geomean of medians',np.exp(np.average(np.log(v[:,3:6]),axis=0,weights=np.sqrt(v[:,6]))).round(2),'of means',np.exp(np.average(np.log(v[:,:3]),axis=0,weights=np.sqrt(v[:,6]))).round(2),'spread',np.std(np.log(v[:,4])).round(2))
