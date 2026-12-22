# render many views in one go (morningside through film.py): r.py [half] VIEW ... -> o/FILM_SEC.jpg at 3840x2160;  my own camera fits in cams.json win
import sys,os,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); sys.argv,a=[sys.argv[0]],sys.argv[1:]
import film as F, cv2; v=F.v
half='half' in a; a=[q for q in a if q!='half']; W,H=(1920,1080) if half else (3840,2160)
C=json.load(open(S+'butler4k/cams.json')) if os.path.exists(S+'butler4k/cams.json') else {}
os.makedirs(S+'butler4k/o',exist_ok=True); e=None
for q in a:
    if q.startswith('@'):     # @name,preset,x,y,z,yaw,pitch,fov
        n,p,*c=q[1:].split(','); c=[float(t) for t in c]; c=c+[0] if len(c)==6 else c; F.lens('tour')
    else: f,s=F.view(q); c=C.get(q) or F.cam(f,s); p=F.preset(f,s); n=f'{f}_{s}'
    F.size(W,H); e=e or v.Engine('/tmp/b4_%d'%os.getpid(),tex=int(os.environ.get('TEX','2048')),frames=14); r=e.shot('s',c,p); cv2.imwrite(f'{S}butler4k/o/{n}.jpg',r.rgb,[1,93])
e.close(); print('ok',len(a))
