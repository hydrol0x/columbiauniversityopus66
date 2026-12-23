"""recam.py OUT.json SEC...: solve tour cameras again on this work tree's model (video_match engine), the eye 1.32 m above the ground"""
import sys,os,json,multiprocessing as mp,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; R=os.getcwd(); os.environ.setdefault('ELOFTR',S+'match/eloftr_outdoor_opt.onnx')
sys.path.insert(0,R+'/tools'); import video_match as v; v.R=R
src=open(S+'filmcam.py').read().split("if __name__")[0].replace("sys.path.insert(0,R+'/tools')","pass").replace("R='/home/user/columbiauniversityopus66'","R=os.getcwd()"); g=dict(__name__='fc'); exec(src,g)
f0=v.fit
def fit(P,uv,cam,k,ff,w=None,iters=40,ground=None): return f0(P,uv,cam,k,ff,w=w,iters=iters,ground=None if ground is None else ground-.28)
v.fit=fit; g['v'].fit=fit
def work(q,out,i):
    e=v.Engine(f'/tmp/rc_{i}')
    while (j:=q.get()) is not None:
        s,c=j
        try:
            img=g['flat']('tour',s); w=e.shot('n',c,'overcast'); c=list(c); c[2]=w.ground+1.35; r=g['solve'](e,img,[],c,g['lens']('tour')[0])
        except Exception as x: r=None; print(s,repr(x)[:200])
        out.put((s,r))
    e.close()
if __name__=='__main__':
    O=sys.argv[1]; P=json.load(open(S+'refvid/tour.poses.json')); 
    try: M=json.load(open(O))
    except Exception: M={}
    T=[int(x) for x in sys.argv[2:]]; q=mp.Queue(); out=mp.Queue(); ps=[mp.Process(target=work,args=(q,out,i)) for i in range(4)]; [p.start() for p in ps]
    for s in T:
        k=str(s) if str(s) in P else min(P,key=lambda x:abs(int(x)-s)); q.put((s,P[k]))
    [q.put(None) for _ in ps]
    for _ in T:
        s,r=out.get()
        if r is None: print(s,'none'); continue
        o=P.get(str(s)); print(s,'ok' if r['ok'] else 'BAD','old',o and [round(x,2) for x in o[:5]],'new',[round(x,2) for x in r['cam'][:5]],r['fit'],flush=True)
        if r['ok']: M[str(s)]=r['cam']
    json.dump(M,open(O,'w'))
