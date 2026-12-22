# video_match: dumps linear light, surface colour, depth and the film for solved frames
import sys,os,json,numpy as np,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; R=os.getcwd(); sys.path.insert(0,R+'/tools'); import video_match as v
out=sys.argv[1]; var=sys.argv[2]; secs=sys.argv[3].split(',') if len(sys.argv)>3 else None
for t in var.split('+'):
    if t in('NOFOG','NOLAMP','NOBAKE'): os.environ[t]='1'
pre=[t[7:] for t in var.split('+') if t.startswith('PRESET=')]
P=json.load(open(S+'refvid/tour.poses.json')); F=json.load(open(S+'refvid/tour.fit.json'))
for t in var.split('+'):
    if '=' in t and not t.startswith('PRESET='): os.environ[t.split('=')[0]]=t.split('=',1)[1]
if not secs or secs==['']:
    secs=[]
    for a in range(0,2016,26):
        c=[(F[s][0]*F[s][0]/F[s][1]/(1+F[s][2]/10),s) for s in (str(k) for k in range(a,a+26,2)) if s in P and s in F]
        if c: secs.append(max(c)[1])
v.FOV,v.K1,v.K2=json.load(open(S+'refvid/lens.json')).get('tour',[55.5,-.08,.01])
os.makedirs(out,exist_ok=True); os.environ['MEASURE']='2'
_env=v.os.environ
class E(v.Engine):
    pass
import subprocess
src=open(R+'/tools/video_match.py').read()
v.W,v.H=640,360
e=v.Engine('/tmp/ld%d'%os.getpid(),tex=512,frames=12)
Y,X=np.mgrid[0:360,0:640]
for s in secs:
    if s not in P: continue
    w=e.shot('s',P[s],pre[0] if pre else v.light(s)); q=np.fromfile(e.out+'/s.lin','<f4'); lum=q[0]; q=q[1:].reshape(360,640,12)[::-1]
    D=dict(lum=lum,cam=np.array(P[s]),hdr=q[...,:3].astype(np.float16),emit=(q[...,7:10].max(-1,keepdims=True)).astype(np.float16),id=w.id[...,0]-1,z=w.z.astype(np.float16),rgb=w.rgb,light=v.light(s))
    if var.startswith('base'):
        i=cv2.imread(S+'refvid/tour/f_%04d.jpg'%(int(s)//2+1)); v.W,v.H=1920,1080; u=v.undistort(cv2.resize(i,(1920,1080),interpolation=cv2.INTER_AREA),v.FOV,v.K1); v.W,v.H=640,360; D['film']=cv2.resize(u,(640,360),interpolation=cv2.INTER_AREA)
    np.savez_compressed(f'{out}/{int(s):04d}.npz',**D)
print(len(secs),' '.join(secs)); e.close()
