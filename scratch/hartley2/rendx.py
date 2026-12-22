# rend.py TEX FRAMES OUTPREFIX item...   item: SEC (stored pose) | "SEC X Y YAW PITCH" (solve first, keep) | "name:preset:x,y,z,yaw,pitch,fov" (free camera)
import sys,os,json,cv2,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hartley2'); import video_matchx as vm
tex,fr,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; PF=os.environ['POSES']; load=lambda: json.load(open(PF))
eng=vm.Engine(os.environ['WORK']+'/vm%d'%os.getpid(),tex=tex,frames=fr)
pic=lambda s: cv2.imread(f"{os.environ['FRAMES']}/f_{int(s)//2+1:04d}.jpg")
for q in sys.argv[4:]:
    if ':' in q:
        n,p,c=q.split(':'); w=eng.shot('s',[float(v) for v in c.split(',')],p); cv2.imwrite(f'{out}{n}.jpg',w.rgb); print(n,'ground',w.ground,flush=True); continue
    v=q.split(); s=v[0]; img=pic(s)
    if len(v)>1:
        r=vm.solve(eng,img,[float(v[1]),float(v[2]),1.7,float(v[3]),float(v[4]),vm.FOV],k=vm.K1,name='s'); cam=r['cam']; e=cam[2]-r['view'].ground; ok=r['ok'] and .8<e<2.8
        print(s,'ok' if ok else 'NOT',r['inl'],r['n'],round(float(r['res']),2),np.round(cam,2),'eye',round(float(e),2),flush=True)
        if ok: K=load(); K[s]=[round(float(a),3) for a in cam]; json.dump(K,open(PF,'w'))
    else: cam=np.array(load()[s])
    w=eng.shot('s',cam,vm.light(s)); u=vm.undistort(img,vm.FOV,vm.K1); cv2.imwrite(f'{out}{s}.jpg',np.vstack([np.hstack([u,vm.overlay(u,w)]),np.hstack([w.rgb,cv2.addWeighted(u,.5,w.rgb,.5,0)])])); print(s,'ground',w.ground,flush=True)
eng.close()

if os.path.exists('post.sh') or os.path.exists('/tmp/claude-0/s/948675706019/scratchpad/hartley2/post.sh'):
    import subprocess; p='/tmp/claude-0/s/948675706019/scratchpad/hartley2/post.sh'; os.rename(p,p+'.run'); subprocess.run(['bash',p+'.run'])
