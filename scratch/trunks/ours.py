# ours.py OUTDIR W H VIEW ...: only our side of film views (or X,Y,Z,YAW,PITCH,FOV@PRESET), video_match engine; the film side is added here by sheet4.py
import sys,os,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.argv0=sys.argv; sys.path.insert(0,S)
import importlib.util; a=sys.argv[1:]; sys.argv=['film.py']
sp=importlib.util.spec_from_file_location('film',S+'film.py'); f=importlib.util.module_from_spec(sp)
try: sp.loader.exec_module(f)
except SystemExit: pass
v=f.v; out,W,H=a[0],int(a[1]),int(a[2]); os.makedirs(out,exist_ok=True); f.size(W,H); e=v.Engine(os.environ.get('TMPDIR','/tmp')+'/ours%d'%os.getpid(),tex=1024,frames=14)
for q in a[3:]:
    if ':' in q and '@' not in q: F,s=f.view(q); f.size(W,H); f.filmcam(F); r=e.shot('s'+s,f.cam(F,s),f.preset(F,s)); n=f'{F}_{s}'
    else: c,p=q.split('@'); r=e.shot('p',[float(k) for k in c.split(',')]+[0],p); n='at_'+c.replace(',','_').replace('-','m')
    cv2.imwrite(f'{out}/{n}.jpg',r.rgb,[1,92])
e.close()
