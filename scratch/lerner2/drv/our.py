# our.py OUTDIR FILM:SEC|name=x,y,z,yaw,pitch[,fov] ... : only our render (rented machine)
import sys,os,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); os.environ['T']='1'
import film as F; v=F.v; o=sys.argv[1]; os.makedirs(o,exist_ok=True); os.environ['FILMCAM']='0'; v.W,v.H=1920,1080
e=v.Engine('/tmp/our%d'%os.getpid(),tex=512,frames=6)
for q in sys.argv[2:]:
    if '=' in q:
        n,c=q.split('='); c=[float(a) for a in c.split(',')]; c=(c+[60.])[:6]+[0.]; p=os.environ.get('PRESET','overcast'); v.FOV,v.K1,v.K2=c[5],0,0
    else: f,s=F.view(q); c=F.cam(f,s); p=F.preset(f,s); n='%s_%04d'%(f,int(s))
    cv2.imwrite('%s/%s.jpg'%(o,n),e.shot('s',c,p),[1,90])
e.close(); print('ok',len(sys.argv)-2)
