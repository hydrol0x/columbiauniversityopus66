"""rend.py OUTDIR VIEW ...   renders each view in 4K once and keeps the pictures (video_match engine, runs on the graphics machine). A view may also be free:NAME:x,y,z,yaw,pitch,fov"""
import sys,os,time; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path.insert(0,S)
import film, cv2
import sys as _s; _s.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/pz4k_tools'); import pzfix
v=film.v; o=sys.argv[1]; os.makedirs(o,exist_ok=True); film.size(3840,2160); t=time.time(); e=v.Engine('/tmp/rend%d'%os.getpid(),tex=int(os.environ.get('TEX','2048')),frames=int(os.environ.get('FR','12')))
for q in sys.argv[2:]:
    if q.startswith('free:'):
        _,n,c=q.split(':'); c=[float(x) for x in c.split(',')]+[0]; r=e.shot('s',c,os.environ.get('PRESET','overcast')); cv2.imwrite(f'{o}/{n}.jpg',r.rgb,[1,92]); continue
    f,s=film.view(q); film.size(3840,2160); print(q,[round(float(t),2) for t in film.cam(f,s)]); r=e.shot('s',film.cam(f,s),film.preset(f,s)); cv2.imwrite(f'{o}/{f}_{s}.jpg',r.rgb,[1,92])
e.close(); print(len(sys.argv)-2,'views in %.0f s'%(time.time()-t))
