"""What has to hold before anybody is shown a picture: gaps even, neighbours flush, no open or folded edges, no slivers, no overlaps, left equals right.
Measured on the finished triangles. check(S,curves,panels) -> (ok, lines of text, rows of the gap table)"""
import numpy as np, shapely; from shapely.geometry import Polygon; from car_mesh import weld; from car_skin import nm; from car_shell import BODY,LAMP
WHERE={'cowF':'bonnet to cowl','bonF':'bonnet to front bumper','lampI':'head lamp, inner end','glT':'rear glass to spoiler','door':'door line (front, sill, rear)','pilB':'between the doors, B pillar','bonS':'bonnet to wing','lampT':'head lamp, upper edge','lampB':'head lamp, lower edge','bumF':'wing to front bumper','sillJ':'wing to sill','foot':'wing to pillar foot','boot':'boot and rear lamps','lidB':'boot to bumper','tailT':'rear lamp, upper edge','tailB':'rear lamp, lower edge','bump':'quarter to rear bumper','flap':'fuel flap','roofS':'roof to side','belt':'belt line','dlo':'window opening','wsS':'windscreen, side','head':'windscreen, top','hedR':'rear glass, top','rgS':'rear glass, side','glB':'rear glass to boot','cowl':'bonnet to windscreen','refl':'reflector','strT':'rear strip, upper','strB':'rear strip, lower','tailI':'rear lamp, inner end','lipS':'spoiler to its dark lip','archF':'cladding, front wheel','archR':'cladding, rear wheel','cladS':'side to sill strip','lowS':'front bumper to lower part','skid':'skid plate','val':'rear bumper to lower part'}
def check(S,c,P,tol=.0003,clear=.024):
    txt=[]; rows=[]; ok=True; say=lambda good,s:(txt.append(('ok    ' if good else 'FAILS ')+s),good)[1]
    # 1, 2: width and height step, every 10 mm, away from corners
    for n,x in c.items():
        if x.gap<=0 or x.mid: continue
        ed=[]; end=min(clear,.2*x.len)
        for p in P:
            for e in p.edges:
                k=np.where((e['name']==n)&~e['free'])[0]
                if len(k)>3: ed.append((p,e,k))
        w=[]; st=[]
        for i,(p,e,k) in enumerate(ed):
            G=e['mouth']; X=G[k,-2]; t=e['t'][k]; Pk,Tk,Nk,Bk=x.frame(t); sa=np.sign(((G[k,0]-Pk)*Bk).sum(1).mean())
            for p2,e2,k2 in ed[i+1:]:
                Y=e2['mouth'][k2,-2]; t2=e2['t'][k2]; P2,_,_,B2=x.frame(t2)
                if np.sign(((e2['mouth'][k2,0]-P2)*B2).sum(1).mean())==sa: continue
                lo,hi=max(t.min(),t2.min())+end,min(t.max(),t2.max())-end; o=np.argsort(t); o2=np.argsort(t2); g=np.arange(lo,hi,.010); far=lambda T:np.abs(g[:,None]-T[None]).min(1)>.008; g=g[~(far(t)|far(t2))] if len(g) else g      # only where both really have an edge
                if len(g)<2: continue
                at=lambda V,tt,oo:np.stack([np.interp(g,tt[oo],V[oo][:,j]) for j in range(3)],1); Pg,Tg,Ng,Bg=x.frame(g); d=at(X,t,o)-at(Y,t2,o2); d=d-(d*Tg).sum(1,keepdims=True)*Tg; d=d-(d*Ng).sum(1,keepdims=True)*Ng;      # across the surface only
                w.append(np.linalg.norm(d,axis=1))
                if p.sink==p2.sink: h=((at(G[k,0],t,o)-at(e2['mouth'][k2,0],t2,o2))*Ng).sum(1); st.append(np.abs(h))
        if not w: ok&=say(False,'%s: no two sides found'%n); continue
        w=np.concatenate(w)*1e3; s=np.concatenate(st).max()*1e3 if st else np.nan; good=abs(w-x.gap*1e3).max()<=tol*1e3 and not s>.3; rows.append((WHERE.get(n,n),x.gap*1e3,w.mean(),w.min(),w.max(),s,len(w),good)); ok&=good
    bad=[r[0] for r in rows if not r[-1]]; say(not bad,'gap width within 0.3 mm and step within 0.3 mm on %d of %d gaps%s'%(len(rows)-len(bad),len(rows),': not '+', '.join(bad) if bad else ''))
    # 3: open edges
    n=0
    for p in P:
        X=np.concatenate([m[0] for m in p.mesh()]); o=np.cumsum([0]+[len(m[0]) for m in p.mesh()]); T=np.concatenate([m[2]+a for m,a in zip(p.mesh(),o)]); X2,_,T2=weld((X,X,T),2e-6); E=np.sort(np.r_[T2[:,:2],T2[:,1:],T2[:,[0,2]]],1); u,k=np.unique(E,axis=0,return_counts=True); b=u[k==1]; M=.5*(X2[b[:,0]]+X2[b[:,1]]); q=S.find(M); dep=((S.at(q)-M)*S.nrm(q)).sum(1)-p.sink; vis=(dep<min(e['f'].max() for e in p.edges)*.5)&(np.abs(M[:,0])>1e-5); n+=vis.sum(); ok&=(vis.sum()==0) or say(False,'%s: %d open edges, first at %s'%(p.name,vis.sum(),M[vis][0].round(3)))
    say(n==0,'no open edge in reach of the eye (%d found)'%n)
    # 4: slivers and folds
    ns=nf=nw=0; worst=9
    for p in P:
        for j,(X,N,T) in enumerate(p.mesh()):
            a,b,d=X[T[:,0]],X[T[:,1]],X[T[:,2]]; f=np.cross(b-a,d-a); l=np.max([np.linalg.norm(b-a,axis=1),np.linalg.norm(d-b,axis=1),np.linalg.norm(a-d,axis=1)],0); h=np.linalg.norm(f,axis=1)/np.maximum(l,1e-12); worst=min(worst,h.min()); s=(h<2e-4).sum(); ns+=s; m=nm(f); 
            if s: say(False,'%s%s: %d triangles thinner than 0.2 mm, first at %s'%(p.name,'' if j==0 else ' (edge)',s,a[h<2e-4][0].round(3)))
            E=np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1); own=np.tile(np.arange(len(T)),3); o=np.lexsort((E[:,1],E[:,0])); E,own=E[o],own[o]; q=np.where((E[1:]==E[:-1]).all(1))[0]; co=(m[own[q]]*m[own[q+1]]).sum(1); lim=np.cos(np.radians(60)) if j==0 else -.2; r=(co<lim).sum(); nf+=r
            if r: k=q[co<lim][0]; say(False,'%s%s: %d folds, first at %s'%(p.name,'' if j==0 else ' (edge)',r,a[own[k]].round(3)))
    ok&=say(ns==0,'no triangle thinner than 0.2 mm (thinnest %.2f mm)'%(worst*1e3)); ok&=say(nf==0,'no folds')
    # 5: overlaps
    U=[(p,Polygon(p.edges[0]['q'],[e['q'] for e in p.edges[1:]])) for p in P]; iv=[p.name for p,u in U if not u.is_valid]; ov=[]
    for i,(p,u) in enumerate(U):
        for r,v in U[i+1:]:
            if u.is_valid and v.is_valid and p.sink==r.sink and u.intersection(v).area>1e-6: ov.append(p.name+' / '+r.name)
    ok&=say(not iv,'no outline crosses itself'+(': '+', '.join(iv) if iv else '')); ok&=say(not ov,'no panel overlaps another'+(': '+', '.join(ov) if ov else '')); w=[x for p in P for x in p.warn]; ok&=say(not w,'no warning while building'+(': '+'; '.join(w[:6]) if w else ''))
    return ok,txt,rows
def table(rows): return ['%-32s %5s %6s %6s %6s %6s'%('gap, mm','wanted','mean','min','max','step')]+['%-32s %5.2f %6.2f %6.2f %6.2f %6s %s'%(r[0],r[1],r[2],r[3],r[4],'%.2f'%r[5] if r[5]==r[5] else 'set in','' if r[7] else '<--') for r in rows]
def mirrored(m):
    """parts come in pairs left, right: largest difference in metres"""
    return max(np.abs(a[1][0]*[-1,1,1]-b[1][0]).max() for a,b in zip(m[::2],m[1::2]))
if __name__=='__main__':
    import sys,pickle,importlib; from car_body import build; M=importlib.import_module('car_shell_'+(sys.argv[2] if len(sys.argv)>2 else 'sedan')); S,c,g,P,m=build(M,*sys.argv[1:2]); ok,txt,rows=check(S,c,P); d=mirrored(m); txt.append(('ok    ' if d<1e-9 else 'FAILS ')+'left equals right (largest difference %.1e mm)'%(d*1e3)); print('\n'.join(table(rows)+txt)); pickle.dump((ok and d<1e-9,txt,rows),open(sys.argv[3] if len(sys.argv)>3 else 'check.pkl','wb')); print('ALL PASS' if ok and d<1e-9 else 'NOT PASSED')
