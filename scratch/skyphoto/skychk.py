import sys,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/skyphoto'); D=sys.argv[1]; ids=sys.argv[2:]; sys.argv=['cm',D]; import cm
S=cm.S; log=[l.split() for l in open(S+'skytime/'+D+'.log') if l.startswith('LIGHT')]; lst=[l.split() for l in open(S+'skytime/'+D+'.txt') if l.strip()]; G={l[0][1:]:g for l,g in zip(lst,log)}
M=np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]])
def cc(a): return np.hypot(a[1],a[2]),np.degrees(np.arctan2(a[2],a[1]))%360
for i in ids:
    z,o,p,m,q,dep=cm.load(i,D); g=G[i]; gain=float(g[2]); on=z['on'].astype(np.float32)/gain*1000; H=on.shape[0]; lp=cm.lab(p); lo=cm.lab(o); sky=m&(dep==0)
    ys=np.where(sky.any(1))[0]; print('photo',i,cm.J[int(i)][0],'el',g[g.index('el')+1],'sun klux %.1f'%(np.dot([.2126,.7152,.0722],[float(v) for v in g[4:7]])/gain))
    for nm,a,b in (('high',0,.25),('mid',.25,.6),('low',.6,1)):
        y0,y1=int(ys[0]+(ys[-1]-ys[0])*a),int(ys[0]+(ys[-1]-ys[0])*b)+1; k=np.zeros_like(sky); k[y0:y1]=sky[y0:y1]
        if k.sum()<300: continue
        c=np.median(on[k],0); X=M@c; a1=np.median(lp[k],0); a2=np.median(lo[k],0); print('  sky %-4s ours %6.0f cd/m2 xy %.3f %.3f | photo L %4.1f C %4.1f h %3.0f | ours L %4.1f C %4.1f h %3.0f'%(nm,X[1],X[0]/X.sum(),X[1]/X.sum(),a1[0],*cc(a1),a2[0],*cc(a2)))
    al=z['alb'].astype(np.float32); off=z['off'].astype(np.float32)/gain*1000; sh=1-off@cm.LUM/np.maximum(on@cm.LUM,1e-6)
    k=m&(dep>0)&(q[...,0]==5)&(sh>.7)
    if k.sum()>300: c=np.median(on[k],0); X=M@c; a1=np.median(lp[k],0); a2=np.median(lo[k],0); print('  stone in sun ours %6.0f cd/m2 xy %.3f %.3f | photo L %4.1f C %4.1f h %3.0f | ours L %4.1f C %4.1f h %3.0f'%(X[1],X[0]/X.sum(),X[1]/X.sum(),a1[0],*cc(a1),a2[0],*cc(a2)))
