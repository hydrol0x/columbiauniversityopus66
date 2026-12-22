# cmp.py OUTDIR name=sec|cam ... : render film cameras (from ba.json / cams.json) in one run and put each beside the undistorted film frame
import sys,json,os,subprocess,cv2,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hamilton'); import gr
HD='/tmp/claude-0/s/948675706019/scratchpad/hamilton'; W,Hh=960,540
C={k:v for k,v in json.load(open(HD+'/ba.json'))['cams'].items()}
if os.path.exists(HD+'/cams.json'): C.update(json.load(open(HD+'/cams.json')))
PM=os.environ.get('POSES','')
if os.path.exists(PM):
    for k,v in json.load(open(PM)).items():
        v=v if isinstance(v,list) else v.get('cam',v); C.setdefault(k,[v[0],v[1],v[2],v[3],v[4],v[6]])
out=sys.argv[1]; os.makedirs(out,exist_ok=True); L=[]
for a in sys.argv[2:]:
    if '=' not in a and a not in C: print('no pose',a); continue
    if '=' in a: n,v=a.split('='); c=list(map(float,v.split(',')))
    else: n=a; x,y,z,yaw,p,r=C[a][:6]; c=[x,y,z,yaw,p,55.5,r]
    L.append((n,c))
s=''.join('%s overcast %s\n'%(n,' '.join('%.4f'%q for q in c)) for n,c in L)
r=subprocess.run(['xvfb-run','-a','-s','-screen 0 1280x800x24','./build/morningside','--tex','512','--shots','-',out,'--size',str(W),str(Hh),'--frames',os.environ.get('FR','2')],input=s,text=True,capture_output=True,env=dict(os.environ,LP_NUM_THREADS='4')); print(r.stdout[-600:],r.stderr[-600:])
for n,c in L:
    f=[p for p in (f'{out}/{n}.png',f'{out}/{n}.jpg') if os.path.exists(p)]
    if not f: print('missing',n); continue
    im=cv2.imread(f[0])
    if n.isdigit():
        fr=gr.und(cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(n)//2+1)),3)[::2,::2]; fr=cv2.resize(gr.und(cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(n)//2+1)),3),(W,Hh),interpolation=cv2.INTER_AREA); im=np.hstack([fr,cv2.resize(im,(W,Hh))])
    cv2.imwrite(f'{out}/c_{n}.jpg',im,[1,88])
