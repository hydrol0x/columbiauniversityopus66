# usage: um.py solve|show|big ... with pose memory; no ground prior on height
import sys,os,json,cv2,numpy as np,math
sys.path.insert(0,'tools'); import video_match as V
SP='/tmp/claude-0/s/948675706019/scratchpad'; PF=os.environ['POSES']; load=lambda: json.load(open(PF))
def keep(s,cam): K=load(); K[str(s)]=[round(float(v),3) for v in cam]; json.dump(dict(sorted(K.items(),key=lambda q:int(q[0]))),open(PF,'w'),indent=0)
pic=lambda s: cv2.imread(f'{SP}/all/f_{int(s)//2+1:04d}.jpg')
_f=V.fit
FREE=os.environ.get('PRIOR','0')=='0'
def fit(P,uv,cam,k,ff,w=None,iters=40,ground=None): return _f(P,uv,cam,k,ff,w,iters,None if FREE else ground)
V.fit=fit
def lab(im,t): im=im.copy(); cv2.putText(im,t,(6,20),0,.55,(0,255,255),2); return im
class Srv:
    def __init__(s): s.d=SP+'/uppercampus/srv'; s.out=s.d
    def shot(s,name,cam,preset='overcast'):
        import time
        n='q%d'%(time.time_ns()//1000%10**9); off=os.path.getsize(s.d+'/out')
        with open(s.d+'/in','w') as f: f.write(f'{n} {preset} '+' '.join('%.4f'%v for v in cam)+'\n')
        t=time.time()
        while True:
            with open(s.d+'/out') as f: f.seek(off); d=f.read()
            if f'done {n}\n' in d: break
            if time.time()-t>230: raise RuntimeError('renderer did not answer')
            time.sleep(.05)
        v=V.read(f'{s.d}/{n}'); os.remove(f'{s.d}/{n}.jpg'); os.remove(f'{s.d}/{n}.msr'); return v
    def close(s): pass
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='solve':
        eng=Srv(); rows=[]
        for q in a[2:]:
            v=q.split(); s=int(v[0]); K=load()
            if len(v)>2: g=[float(v[1]),float(v[2]),1.7,float(v[3]),float(v[4]) if len(v)>4 else 6,V.FOV]
            elif len(v)==2: g=list(K[v[1]])
            else: g=list(K[str(s)])
            r=V.solve(eng,pic(s),g,k=V.K1,name='s'); c=r['cam']; ok=r['ok']
            print(f"{s} {'ok ' if ok else 'NO '} {r['inl']}/{r['n']} med {r['res']:.1f}px  x {c[0]:.1f} y {c[1]:.1f} z {c[2]:.2f} yaw {c[3]:.1f} pitch {c[4]:.1f} roll {c[6]:.1f} floor {c[2]-1.6:.2f} (model {r['view'].ground:.2f})",flush=True)
            if ok: keep(s,c)
            w=eng.shot('s',c if ok else g); u=V.undistort(pic(s),V.FOV,V.K1); rows.append(np.hstack([lab(u,str(s)),V.overlay(u,w),w.rgb]))
        cv2.imwrite(a[1],np.vstack(rows)); eng.close()
    elif a[0]=='show':   # rows of picture | render at 640 (or W arg)
        eng=Srv(); rows=[]
        for s in a[2:]:
            c=np.array(load()[s]); w=eng.shot('s',c); u=V.undistort(pic(s),V.FOV,V.K1); rows.append(np.hstack([lab(u,s),w.rgb]))
        n=2 if len(rows)>3 else 1
        while len(rows)%n: rows.append(rows[-1]*0)
        cv2.imwrite(a[1],np.vstack([np.hstack(rows[i:i+n]) for i in range(0,len(rows),n)])); eng.close()
    elif a[0]=='big':
        c=np.array(load()[a[2]]); u=V.undistort(pic(a[2]),V.FOV,V.K1); V.W,V.H=1280,720; eng=V.Engine(SP+'/uppercampus/e%d'%os.getpid(),tex=1024,frames=12); w=eng.shot('s',c,a[3] if len(a)>3 else 'overcast'); cv2.imwrite(a[1],np.vstack([cv2.resize(u,(1280,720),interpolation=cv2.INTER_CUBIC),w.rgb])); eng.close()
