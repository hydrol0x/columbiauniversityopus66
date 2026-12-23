"""pc.py survey TAG SEC...     film | ours at 960x540 -> o/sv_TAG_SEC.jpg (morningside + video_match engine)
pc.py crop TAG SEC,U,V,W[,H] ...   4K cut-outs -> o/SEC_U_film.jpg and o/SEC_U_TAG.jpg
pc.py view TAG LIST.txt          free views: name preset x y z yaw pitch fov (z under 10 above ground), 1600x900"""
import sys,os,cv2,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); a=sys.argv[1:]; sys.argv=['film.py','raw']
import film as f
v=f.v; O='/tmp/claude-0/s/948675706019/scratchpad/plants2/o/'; os.makedirs(O,exist_ok=True); k,tag=a[0],a[1]; KN={'_'.join(t.split(',')[:2]):t for t in open('/tmp/claude-0/s/948675706019/scratchpad/plants2/crops.txt').read().split() if ',' in t}; a=a[:2]+[KN.get(t,t) for t in a[2:]]; tmp=os.environ.get('TMPDIR','/tmp')+'/pc%d'%os.getpid()
def src(q): return q.split(':') if ':' in q else ('tour',q)
if k=='survey':
    f.size(960,540); e=v.Engine(tmp,tex=1024,frames=8)
    for q in a[2:]:
        F,s=src(q); s=str(int(s)//2*2)
        P=f.poses(F)
        if s not in P: continue
        f.lens(F); u=cv2.resize(f.film(F,s),(960,540),interpolation=cv2.INTER_AREA); f.size(960,540); r=e.shot('s',P[s],f.preset(F,s)).rgb; cv2.imwrite(O+f'sv_{tag}_{F}{int(s):04d}.jpg',np.hstack([u,r]),[1,88])
    e.close()
elif k=='crop':
    by={}
    for q in a[2:]: t=q.split(','); by.setdefault(t[0],[]).append([int(x) for x in t[1:]])
    f.size(3840,2160); e=v.Engine(tmp,tex=2048,frames=14)
    for q,C in by.items():
        F,s=src(q); s=str(int(s)//2*2); f.lens(F); c=f.cam(F,s); f.size(3840,2160); r=e.shot('s',c,f.preset(F,s)).rgb; u=None
        for t in C:
            U,V,w=t[:3]; h=t[3] if len(t)>3 else w*3//4; x=min(max(0,U-w//2),3840-w); y=min(max(0,V-h//2),2160-h); n=O+f'{F if F!="tour" else ""}{s}_{U}_'
            if not os.path.exists(n+'film.jpg'): u=f.film(F,s) if u is None else u; cv2.imwrite(n+'film.jpg',u[y:y+h,x:x+w],[1,92])
            cv2.imwrite(n+tag+'.jpg',r[y:y+h,x:x+w],[1,92])
    e.close()
elif k=='view':
    f.size(1600,900); e=v.Engine(tmp,tex=2048,frames=14)
    for l in open(a[2]):
        t=l.split()
        if len(t)<8: continue
        cv2.imwrite(O+f'v_{t[0]}_{tag}.jpg',e.shot('s',[float(x) for x in t[2:8]]+[0],t[1]).rgb,[1,92])
    e.close()
