import sys,json,re,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
B=dict(Dodge='1084457',Philosophy='1084458',Kent='1082159',Avery='1084460',Fayerweather='1084459',Schermerhorn='1084461',SchermExt='1084463',StPauls='1084464',Lewisohn='1084465',Earl='1084466',Mathematics='1084467',Havemeyer='1084468',HavExt='1084469',Buell='1084471',Uris='1084473',Hamilton='1084846',Hartley='1084845',Wallach='1082160',JohnJay='1083301',Furnald='1082163',Pulitzer='1082164',Lerner='1082166',Butler='1082165',Mudd='1084474',CS='1084475',Schapiro='1084476')
z=np.load(S+'refvid/index.npz'); ss,X=z['tour_s'],z['tour_x']; P=F.poses('tour'); F.lens('tour'); F.size(3840,2160); out={}
f=None
for name,b in B.items():
    try: bx=F.box(b)
    except SystemExit: print('no',name); continue
    rows=[]
    for i,s in enumerate(ss):
        c=P.get(str(s))
        if c is None: continue
        x=X[i]; k=(x[...,0]>bx[0])&(x[...,0]<bx[2])&(x[...,1]>bx[1])&(x[...,1]<bx[3])&(x[...,2]>bx[4]+1)
        if k.sum()<60: continue
        dx=np.roll(x,-1,1)-np.roll(x,1,1); dy=np.roll(x,-1,0)-np.roll(x,1,0); n=np.cross(dx,dy); n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-9; d=np.array(c[:3])-x; r=np.linalg.norm(d,axis=2); cs=np.abs((n*d).sum(2))/r
        q=v.focal(c[5])/r*np.where(np.abs(n[...,2])<.15,1,0)*np.where(cs>.5,cs,0); q=np.where(k&np.isfinite(q),q,0); q[:3]=q[-3:]=0; q[:,:3]=q[:,-3:]=0
        for y0 in range(0,90,10):
            for x0 in range(0,160,10):
                t=q[y0:y0+10,x0:x0+10]; j=np.unravel_index(t.argmax(),t.shape)
                if t[j]>70: rows.append((float(t[j]),int(s),(x0+int(j[1]))*24+12,(y0+int(j[0]))*24+12))
    rows.sort(reverse=True); sel=[]; cnt={}
    for r in rows:
        if cnt.get(r[1],0)>=5: continue
        cnt[r[1]]=cnt.get(r[1],0)+1; sel.append(r)
        if len(cnt)>=9 and len(sel)>=40: break
    out[name]=sel[:45]; print(name,len(rows),[(int(r[0]),r[1]) for r in sel[:6]])
json.dump(out,open(S+'texbrick/f4/cand.json','w'))
