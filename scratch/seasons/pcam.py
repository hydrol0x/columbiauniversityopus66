# solves the cameras of dated photographs: renders on the graphics machine (only lists of cameras go there), matches here
import sys, os, json, math, subprocess, cv2, numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae0b6a7369368ad07/tools')
import video_match as vm
S='/tmp/claude-0/s/948675706019/scratchpad'; D=S+'/seasons/cam'; os.makedirs(D,exist_ok=True); L=json.load(open(S+'/ownphotos/list.json')); PF=S+'/seasons/photocams.json'
def photo(i, w=640, h=360):
    m=cv2.imread(f'{S}/ownphotos/img/{L[i][1]}'); H0,W0=m.shape[:2]      # central part with the shape 16:9 or, when wider, bars above and below
    if W0/H0 < w/h: c=int(W0*h/w); y=(H0-c)//2; m=m[y:y+c]; r=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)
    else: nh=int(round(H0*w/W0)); r=np.zeros((h,w,3),np.uint8); y=(h-nh)//2; r[y:y+nh]=cv2.resize(m,(w,nh),interpolation=cv2.INTER_AREA)
    return r
def fov0(i):
    m=L[i]; W0,H0=eval(m[2]); f=float(m[3]); f=24. if f<10 else f; f*=1.005; full=max(W0,H0); fx=full*f/24*.694*1.0; k=1 if W0>H0 else W0/full; return 2*math.degrees(math.atan(.5*(W0 if W0<H0 else full)*9/16/fx))
def batch(jobs, pre):      # jobs: name -> cam
    lst=D+'/l.txt'; open(lst,'w').write('\n'.join(f'{n} {pre.get(n,"summer")} '+' '.join('%.4f'%v for v in c) for n,c in jobs.items())+'\n')
    subprocess.run([S+'/slot','xvfb-run','-a','-s','-screen 0 1280x800x24','./build/morningside','--tex','256','--shots',lst,D,'--size','640','360','--frames','2'],env=dict(os.environ,MEASURE='1'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,cwd='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae0b6a7369368ad07')
class Eng:
    def __init__(s,n): s.n=n
    def shot(s,name,cam,preset): return vm.read(f'{D}/{s.n}')
if __name__=='__main__':
    G=json.load(open(sys.argv[1])); rounds=int(sys.argv[2]) if len(sys.argv)>2 else 3; out=json.load(open(PF)) if os.path.exists(PF) else {}; cur={}; best={}
    for n,g in G.items(): i=int(n.split('_')[0]); c=list(g['cam']); c=c+[fov0(i)] if len(c)==5 else c; cur[n]=c+[0.]*(7-len(c))
    pre={n:g.get('pre','summer') for n,g in G.items()}
    for it in range(rounds):
        batch(cur,pre)
        for n in list(cur):
            i=int(n.split('_')[0]); img=photo(i)
            try: r=vm.solve(Eng(n),img,cur[n],0.,1 if it else 0,rounds=1)
            except Exception as e: print(n,'failed',e); cur.pop(n); continue
            print(it,n,'n',r['n'],'inl',r['inl'],'res %.2f'%r['res'],np.round(r['cam'],2).tolist(),flush=True)
            if r['n']<24: cur.pop(n); continue
            if n not in best or r['inl']>best[n][0]: best[n]=(r['inl'],r['res'],r['cam'].tolist())
            c=r['cam'].tolist(); cur[n]=c
        if not cur: break
    for n,(inl,res,c) in best.items():
        i=n.split('_')[0]
        if inl>40 and (i not in out or inl>out[i]['inl'] or len(sys.argv)>3): out[i]=dict(inl=inl,res=res,cam=[round(v,3) for v in c])
    json.dump(out,open(PF,'w'),indent=0)
