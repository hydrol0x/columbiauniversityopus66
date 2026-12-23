# multi.py OUTPREFIX item...: "380" big pair; "s464" re-solve from the stored pose first (640x360), then pair; "NAME:x,y,z,yaw,pitch,fov" free camera
import sys,os,json,numpy as np,cv2
R=os.getcwd(); sys.path.insert(0,R+'/tools'); import video_match as v
PF=os.environ['POSES']; F=os.environ['FRAMES']; work=os.environ.get('WORK','/tmp')+'/mu%d'%os.getpid(); L=lambda: json.load(open(PF)); pic=lambda s: cv2.imread(f'{F}/f_{int(s)//2+1:04d}.jpg')
pre,it=sys.argv[1],sys.argv[2:]
sv=[a[1:] for a in it if a[0]=='s']
if sv:
    e=v.Engine(work)
    for s in sv:
        try:
            r=v.solve(e,pic(s),L()[s],k=v.K1,name='s'); c=r['cam']; g=c[2]-r['view'].ground; ok=r['ok'] and .8<g<2.8; print(s,'solved' if ok else 'NOT',r['inl'],r['n'],'%.1f'%r['res'],np.round(c,2),'eye %.2f'%g,flush=True)
            if ok: K=L(); K[s]=[round(float(x),3) for x in c]; json.dump(K,open(PF,'w'),indent=0)
        except Exception as x: print(s,'err',x)
    e.close()
v.W,v.H=960,540; e=v.Engine(work,tex=512,frames=6)
for a in it:
    if ':' in a: n,c=a.split(':'); w=e.shot('s',[float(x) for x in c.split(',')]+[0]); cv2.imwrite(f'{pre}{n}.jpg',w.rgb); continue
    s=a.lstrip('s'); v.W,v.H=640,360; u=v.undistort(pic(s),v.FOV,v.K1); v.W,v.H=960,540; w=e.shot('s',L()[s]); cv2.imwrite(f'{pre}{s}.jpg',np.vstack([cv2.resize(u,(960,540),interpolation=cv2.INTER_CUBIC),w.rgb])); print('wrote',s,flush=True)
e.close()
