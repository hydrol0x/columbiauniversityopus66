"""refit.py FILM [PROCS] [FROM TO]   solve every known camera of a film again against the present model (and try the missing ones from their neighbours).
Prints one line per frame: R sec old(n4 n median) new(n4 n median) moved camera...   merge.py-like step: refit.py merge FILM LOG"""
import sys,os,json,time,numpy as np,multiprocessing as mp
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S)
def score(v,fc,w,img):
    p,q,_=v.match(w.rgb,img); xi,yi=np.clip(p.astype(int),0,[v.W-1,v.H-1]).T; z=w.z[yi,xi]; m=w.id[yi,xi,0]; g=(z>.6)&(z<900)&fc.lit(img,q)&~np.isin(m,list(fc.LOOSE)); d=np.linalg.norm(p[g]-q[g],axis=1); return p[g],q[g],z[g].astype(float),[int((d<3).sum()),int(g.sum()),round(float(np.median(d)),2) if g.any() else 99.]
def job(film,q,wid,air):
    import filmcam as fc; v=fc.v; fov=fc.lens(film)[0]; eng=v.Engine(f'/tmp/rf_{film}_{wid}')
    while (j:=q.get()) is not None:
        s,c0,known,starts=j; img=fc.flat(film,s)
        if img is None: continue
        pre=v.light(s) if film=='tour' else 'overcast'
        try:
            best=None; first=None
            for cs in starts:
              cam=np.array(cs,float); mine=None
              for it in range(6):
                  w=eng.shot('p',cam,pre); at=fc.degs(w.cam); p,u,z,sc=score(v,fc,w,img)
                  if first is None: first=sc
                  mine=max(mine or 0,sc[0])
                  if best is None or sc[0]>best[0][0]: best=(sc,[round(float(x),3) for x in cam],float(cam[2]-w.ground))
                  elif it>2 or it>1 and sc[0]<.5*best[0][0]: break
                  if sc[1]<50: break
                  P=v.unproject(p,z,at); ini=[at]; r=fc.pnp(P,u,fov)
                  if r is not None and np.linalg.norm(r[0][:3]-np.array(c0[:3]))<(20 if air else 8): ini.append(r[0])
                  c2=[v.fit(P,u,c,0.,0,w=np.ones(len(P)),ground=None if air else w.ground) for c in ini]; new=max(c2,key=lambda c:(c[2]<3).sum())[0]
                  if np.linalg.norm(new[:3]-cam[:3])<.02 and it>1: break
                  cam=np.array(new,float)
            d=float(np.linalg.norm(np.array(best[1][:3])-np.array(c0[:3])))
            print('R',s,int(known),*first,*best[0],round(d,2),round(best[2],2),*best[1],flush=True)
        except Exception as e: print('Error',s,repr(e)[:160],flush=True); eng.close(); eng=v.Engine(f'/tmp/rf_{film}_{wid}')
    eng.close()
if __name__=='__main__':
    a=sys.argv
    if a[1]=='merge':
        f=S+f'refvid/{a[2]}.poses.json'; P=json.load(open(f)); air=a[2].startswith('drone'); n=[0,0,0]; mv=[]; bad=[]
        for l in open(a[3]):
            t=l.split()
            if not t or t[0]!='R': continue
            s,known=t[1],t[2]=='1'; o,nw=[float(x) for x in t[3:6]],[float(x) for x in t[6:9]]; d,eye=float(t[9]),float(t[10]); c=[float(x) for x in t[11:]]
            good=nw[0]>=60 and nw[0]>.35*nw[1] and (air or .7<eye<3.4)
            if known and good and nw[0]>1.08*o[0]: P[s]=c; n[0]+=1; mv.append((d,s))
            elif known: n[1]+=1; (nw[0]<40 or nw[0]<.2*nw[1]) and bad.append(int(s))
            elif good and nw[0]>=90 and nw[0]>.45*nw[1]: P[s]=c; n[2]+=1
        os.replace(f,f+'.old'); json.dump({k:P[k] for k in sorted(P,key=int)},open(f,'w')); print('bettered',n[0],'kept',n[1],'new',n[2],'weak',bad); print('largest moves',[(s,d) for d,s in sorted(mv)[::-1][:30]]); sys.exit()
    film=a[1]; n=int(a[2]) if len(a)>2 else 6; A,B=(int(a[3]),int(a[4])) if len(a)>4 else (0,99999); P={int(k):w for k,w in json.load(open(S+f'refvid/{film}.poses.json')).items()}; N=len([f for f in os.listdir(S+'refvid/'+film) if f.endswith('.jpg')]); J=[]
    for s in range(0,2*N,2):
        if not A<=s<=B: continue
        if s in P: J.append((s,P[s],True,[P[s]]+[P[t] for t in (s-2,s+2,s-4,s+4) if t in P and np.linalg.norm(np.array(P[t][:3])-np.array(P[s][:3]))>.4][:3]))
        else:
            k=min(P,key=lambda t:abs(t-s))
            if abs(k-s)<=8: J.append((s,P[k],False,[P[t] for t in (s-2,s+2,s-4,s+4,s-6,s+6,k) if t in P][:3]))
    q=mp.Queue(); [q.put(j) for j in J]; [q.put(None) for _ in range(n)]; t=time.time(); ps=[mp.Process(target=job,args=(film,q,i,film.startswith('drone'))) for i in range(n)]; [p.start() for p in ps]; [p.join() for p in ps]; print('done',len(J),round(time.time()-t))
