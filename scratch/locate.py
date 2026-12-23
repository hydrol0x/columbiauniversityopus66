"""locate.py lens FILM            measure a film's lens from frames that show the same places as solved frames of other films
locate.py find FILM [STEP] [air]   look up every STEP-th second among all solved frames of all films (DINOv2), solve it photo to photo and against the model, keep the safe ones as seeds"""
import sys,os,json,time,math,numpy as np,cv2,multiprocessing as mp
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import filmcam as fc; v=fc.v; D='/ref/db/'; NET='/ref/dinov2.onnx'
def prep(i): return cv2.resize(i,(392,224),interpolation=cv2.INTER_AREA)
def net():
    import onnxruntime as o; return o.InferenceSession(NET,None,providers=['CPUExecutionProvider'])
def desc(n,I):
    out=[]; k=n.get_inputs()[0].name; u=lambda x:x/np.linalg.norm(x,axis=1,keepdims=True)
    for i in range(0,len(I),32):
        b=(I[i:i+32][...,::-1].astype(np.float32)/255-np.array([.485,.456,.406],np.float32))/np.array([.229,.224,.225],np.float32); t=n.run(None,{k:b.transpose(0,3,1,2)})[0]; p=t[:,1:]; h=p.reshape(len(t),16,28,-1)
        out.append(np.concatenate([u(t[:,0]),u((np.maximum(p,1e-6)**3).mean(1)**(1/3)),u((np.maximum(-p,1e-6)**3).mean(1)**(1/3))]+[.7*u(h[:,:12,s:s+14].mean((1,2))) for s in(0,14)],1).astype(np.float32))
    return np.concatenate(out)
def load(films,skip=None):       # all solved frames: descriptors, cameras, names
    n=net(); E=[];C=[];N=[]
    for f in films:
        p=f'{S}refvid/{f}.poses.json'
        if not os.path.exists(p) or f==skip: continue
        P=json.load(open(p)); ss=[int(s) for s in P if os.path.exists(f'{S}refvid/{f}/f_{int(s)//2+1:04d}.jpg')]; I=np.array([prep(fc.pic(f,s)) for s in ss]); E.append(desc(n,I)); C+=[P[str(s)] for s in ss]; N+=[(f,s) for s in ss]
    return np.concatenate(E),C,N,n
def pick(x,C,N,top):
    o=np.argsort(-x); r=[]
    for i in o[:400]:
        if all(np.linalg.norm(np.array(C[i][:3])-np.array(C[j][:3]))>4 or abs((C[i][3]-C[j][3]+180)%360-180)>25 for j in r): r.append(int(i))
        if len(r)>=top: break
    return r
def raw3d(eng,film,s,c,img):     # points of a solved frame matched in an unsolved picture with its lens still in: world points, pixels
    w=eng.shot('n',c); im=fc.flat(film,s); p,q,_=v.match(im,img)
    if len(p)<60: return None
    xi,yi=np.clip(p.astype(int),0,[v.W-1,v.H-1]).T; z=w.z[yi,xi]; g=(z>.6)&(z<300)&fc.lit(im,p); return v.unproject(p[g],z[g].astype(float),fc.degs(w.cam)),q[g]
def lensjob(film,q,out,i):
    eng=v.Engine(f'/tmp/ll_{film}_{i}')
    while (j:=q.get()) is not None:
        s,L=j; img=fc.pic(film,s); best=None
        for f,t,c in L:
            try: r=raw3d(eng,f,t,c,img)
            except Exception: eng.close(); eng=v.Engine(f'/tmp/ll_{film}_{i}'); continue
            if r is None: continue
            for fov in range(34,102,5):
                a=fc.pnp(r[0],r[1],float(fov))
                if a and (best is None or a[1]>best[0]): best=(a[1],a[0],r,fov)
        out.put((s,best))
    eng.close()
def lens(film,films,n=36):
    E,C,N,nt=load(films,film); M=len([f for f in os.listdir(S+'refvid/'+film) if f.endswith('.jpg')]); ss=[2*int(k) for k in np.linspace(3,M-4,n)]; ss=[s for s in ss if fc.pic(film,s) is not None]; X=desc(nt,np.array([prep(fc.pic(film,s)) for s in ss]))@E.T; q=mp.Queue();out=mp.Queue(); [q.put((s,[(*N[i],C[i]) for i in pick(x,C,N,5)])) for s,x in zip(ss,X)]; del nt; [q.put(None) for _ in range(5)]; ps=[mp.Process(target=lensjob,args=(film,q,out,i)) for i in range(5)]; [p.start() for p in ps]; B=[]
    for _ in ss:
        s,b=out.get()
        if b and b[0]>90: B.append((s,b)); print(s,'inliers',b[0],'fov',b[3],'at',np.round(b[1][:4],1),flush=True)
    os.makedirs(S+'lens',exist_ok=True); D={}
    for s,b in B: D[f'P{s}']=b[2][0].astype(np.float32); D[f'u{s}']=b[2][1].astype(np.float32); D[f'c{s}']=np.array(b[1])
    np.savez(f'{S}lens/{film}_0.npz',**D); print(film,len(B),'of',len(ss),'frames placed; fov votes',sorted(b[3] for _,b in B))
def solver(film,q,out,i,air):
    fov=fc.lens(film)[0]; eng=v.Engine(f'/tmp/lc_{film}_{i}')
    while (j:=q.get()) is not None:
        s,L=j; img=fc.flat(film,s); best=None
        for f,t,c in L:
            try: r=fc.solve(eng,img,[(fc.flat(f,t),c)],None,fov,air,rounds=2)
            except Exception as e: print('Error',s,repr(e)[:150],flush=True); eng.close(); eng=v.Engine(f'/tmp/lc_{film}_{i}'); continue
            if r and (best is None or r['fit'][0]+r['fit'][3]>best['fit'][0]+best['fit'][3]): best=r; best['ref']=f'{f}:{t}'
            if best and best['ok'] and best['fit'][0]>200 and best['fit'][3]>150: break
        out.put((s,best))
    eng.close()
def find(film,films,step=8,air=False,top=5,procs=8):
    E,C,N,nt=load(films,None); PF=f'{S}refvid/{film}.poses.json'; FF=f'{S}refvid/{film}.fit.json'; P=json.load(open(PF)) if os.path.exists(PF) else {}; F=json.load(open(FF)) if os.path.exists(FF) else {}
    M=len([f for f in os.listdir(S+'refvid/'+film) if f.endswith('.jpg')]); ss=[s for s in range(0,2*M,step) if str(s) not in P and not (str(s-2) in P or str(s+2) in P) and fc.pic(film,s) is not None]; X=desc(nt,np.array([prep(fc.pic(film,s)) for s in ss]))@E.T; q=mp.Queue();out=mp.Queue(); [q.put((s,[(*N[i],C[i]) for i in pick(x,C,N,top)])) for s,x in zip(ss,X)]; del nt; [q.put(None) for _ in range(procs)]; ps=[mp.Process(target=solver,args=(film,q,out,i,air)) for i in range(procs)]; [p.start() for p in ps]; t=last=time.time(); ok=0
    for k in range(len(ss)):
        s,r=out.get()
        if r and r['ok'] and r['fit'][0]>=70 and (r['fit'][3]>=60 or r['fit'][0]>250): P[str(s)]=r['cam']; F[str(s)]=r['fit']; ok+=1
        if time.time()-last>15 or k==len(ss)-1: last=time.time(); print(f'{film}: {ok} placed of {k+1} tried, {len(ss)} in all, {time.time()-t:.0f} s',flush=True); json.dump(dict(sorted(P.items(),key=lambda k:int(k[0]))),open(PF,'w')); json.dump(dict(sorted(F.items(),key=lambda k:int(k[0]))),open(FF,'w'))
def airrend(jobs,out,i):
    eng=v.Engine(f'/tmp/la_{i}',tex=256,frames=1)
    for k,c in jobs:
        try: w=eng.shot('n',c); out.put((k,prep(w.rgb),float(np.percentile(w.z[w.z>0],5)) if (w.z>0).sum()>9000 else 0.))
        except Exception: eng.close(); eng=v.Engine(f'/tmp/la_{i}',tex=256,frames=1); out.put((k,None,0.))
    eng.close(); out.put((None,None,0.))
def airdb(procs=7):              # our own model seen from the air on a grid: descriptors to look drone pictures up with
    C=[[x,y,z,yaw,p,50.,0.] for z,p,st in((62,-6,60),(85,-14,55),(115,-14,75)) for x in range(-330,361,st) for y in range(-380,421,st) for yaw in range(0,360,45)]; out=mp.Queue(); J=list(enumerate(C)); [mp.Process(target=airrend,args=(J[i::procs],out,i),daemon=True).start() for i in range(procs)]; I={}; done=0; t=time.time(); os.makedirs(D,exist_ok=True)
    while done<procs:
        k,im,z=out.get()
        if k is None: done+=1; continue
        if im is not None and z>9: I[k]=im
        if len(I)%500==0: print('rendered',len(I),'of',len(C),round(time.time()-t),'s',flush=True)
    ks=sorted(I); E=desc(net(),np.array([I[k] for k in ks])); np.savez(D+'air.npz',E=E,C=np.array([C[k] for k in ks])); print('air views kept',len(ks),'of',len(C),round(time.time()-t),'s')
def airjob(film,q,out,i):
    eng=v.Engine(f'/tmp/lb_{film}_{i}')
    while (j:=q.get()) is not None:
        s,L=j; img=fc.pic(film,s); best=None
        for c in L:
            for rep in range(2):          # once from the grid view, once more from where that puts us
                try: w=eng.shot('n',c); p,qq,_=v.match(w.rgb,img)
                except Exception: eng.close(); eng=v.Engine(f'/tmp/lb_{film}_{i}'); break
                if len(p)<50: break
                xi,yi=np.clip(p.astype(int),0,[v.W-1,v.H-1]).T; z=w.z[yi,xi]; g=(z>2)&(z<1500)
                if g.sum()<50: break
                P=v.unproject(p[g],z[g].astype(float),fc.degs(w.cam)); u=qq[g]; b=None
                for fov in range(36,48,3):
                    a=fc.pnp(P,u,float(fov))
                    if a and (b is None or a[1]>b[1]): b=(a[0],a[1],(P,u),fov)
                if not b or b[1]<25: break
                if best is None or b[1]>best[0]: best=(b[1],b[0],b[2],b[3])
                c=[float(x) for x in b[0]]
                if not(20<c[2]<400): break
            if best and best[0]>350: break
        out.put((s,best))
    eng.close()
def air(film,step=16,procs=6,top=8):
    z=np.load(D+'air.npz'); C=z['C'].tolist(); M=len([f for f in os.listdir(S+'refvid/'+film) if f.endswith('.jpg')]); ss=[s for s in range(4,2*M,step) if fc.pic(film,s) is not None]; X=desc(net(),np.array([prep(fc.pic(film,s)) for s in ss]))@z['E'].T; q=mp.Queue();out=mp.Queue(); N=[0]*len(C)
    for s,x in zip(ss,X):
        o=np.argsort(-x); r=[]
        for i in o[:600]:
            if all(np.linalg.norm(np.array(C[i][:3])-np.array(C[j][:3]))>40 or abs((C[i][3]-C[j][3]+180)%360-180)>40 for j in r): r.append(int(i))
            if len(r)>=top: break
        q.put((s,[C[i] for i in r]))
    [q.put(None) for _ in range(procs)]; [mp.Process(target=airjob,args=(film,q,out,i)).start() for i in range(procs)]; Dd={}; n=0
    for _ in ss:
        s,b=out.get()
        if b and b[0]>90: n+=1; print(s,'inliers',b[0],'of',len(b[2][0]),'fov',b[3],'at',np.round(b[1][:5],1),flush=True); Dd[f'P{s}']=b[2][0].astype(np.float32); Dd[f'u{s}']=b[2][1].astype(np.float32); Dd[f'c{s}']=np.array(b[1])
    os.makedirs(S+'lens',exist_ok=True); np.savez(f'{S}lens/{film}_0.npz',**Dd); print(film,n,'of',len(ss),'placed')
def seedjob(film,q,out,i):
    fov=fc.lens(film)[0]; eng=v.Engine(f'/tmp/ls_{film}_{i}')
    while (j:=q.get()) is not None:
        s,c=j; r=None
        try: r=fc.solve(eng,fc.flat(film,s),[],[*c[:5],fov,c[6]],fov,True,rounds=4)
        except Exception as e: print('Error',s,repr(e)[:120],flush=True); eng.close(); eng=v.Engine(f'/tmp/ls_{film}_{i}')
        out.put((s,r))
    eng.close()
def seed(film,procs=5):          # the drone cameras found while the lens was being measured, solved again with the lens known
    z=np.load(f'{S}lens/{film}_0.npz'); ss=[int(k[1:]) for k in z.files if k[0]=='c']; q=mp.Queue();out=mp.Queue(); [q.put((s,[float(x) for x in z[f'c{s}']])) for s in ss]; [q.put(None) for _ in range(procs)]; [mp.Process(target=seedjob,args=(film,q,out,i)).start() for i in range(procs)]; P={};F={}
    for _ in ss:
        s,r=out.get()
        if r and r['ok']: P[s]=r['cam']; F[s]=r['fit']
    json.dump({str(k):P[k] for k in sorted(P)},open(f'{S}refvid/{film}.poses.json','w')); json.dump({str(k):F[k] for k in sorted(F)},open(f'{S}refvid/{film}.fit.json','w')); print(film,'seeds',len(P),'of',len(ss),'median error',np.median([f[2] for f in F.values()]) if F else None)
if __name__=='__main__':
    a=sys.argv; ALL=['tour','feb21','oct23','kid','drone1','drone2']
    if a[1]=='airdb': airdb()
    elif a[1]=='seed': seed(a[2])
    elif a[1]=='air': air(a[2],*(int(x) for x in a[3:4]))
    elif a[1]=='lens': lens(a[2],ALL)
    else: find(a[2],ALL,int(a[3]) if len(a)>3 else 8,len(a)>4 and a[4]=='air')
