# cmp.py TAG VIEW ... : our render from my fitted cameras, saved as c_VIEW_TAG.jpg (4K). morningside is hidden behind v.Engine
import sys,json,os,cv2; F='/tmp/claude-0/s/948675706019/scratchpad/fountain/'; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as f
v=f.v; cam=json.load(open(F+'cams.json')); tag=sys.argv[1]; e=None
for q in sys.argv[2:]:
    if q in cam: c=list(cam[q]); c[2]-=.039; p=os.environ.get('PRESET') or f.preset(*q.split(':'))
    else: n,p,*c=q.split(','); q=n; c=[float(t) for t in c]+[0]       # NAME,preset,x,y,z,yaw,pitch,fov
    f.size(int(os.environ.get('W',3840)),int(os.environ.get('W',3840))*9//16); e=e or v.Engine(F+'tmp/e%d'%os.getpid(),tex=int(os.environ.get('TEX',2048)),frames=int(os.environ.get('FR',12))); r=e.shot('s',c,p); cv2.imwrite(F+'c_%s_%s.jpg'%(q.replace(':','_'),tag),r.rgb,[1,93])
e.close()
