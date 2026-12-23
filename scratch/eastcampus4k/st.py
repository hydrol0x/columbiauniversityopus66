# st.py OUT film sec ax val a0 a1 z0 z1 mm   using refvid poses
import sys,json; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path.insert(0,S+'/wien4k'); import strip,cam,cv2,glob
o,film,sec,ax=sys.argv[1:5]; val,a0,a1,z0,z1,mm=map(float,sys.argv[5:11]); p=json.load(open(f'{S}/refvid/{film}.poses.json')); print(film,sec,p.get(sec))
strip.load=lambda: {'p':p[sec]}
f=glob.glob(f'{S}/refvid/{film}/f_{int(sec)//2+1:04d}*'); print(f); i=cv2.imread(f[0]); r=strip.rect(i,'p',ax,val,a0,a1,z0,z1,mm); cv2.imwrite(o,strip.grid(r,a0,a1,z0,z1,mm),[1,90]); print(r.shape)
