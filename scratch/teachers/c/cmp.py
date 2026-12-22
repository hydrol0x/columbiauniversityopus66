# film | ours at the same crop, cameras from cams2.json (undistorted frames). cmp.py OUTDIR name:sec[:x,y,w,h] ...   sec may be a free camera "cam=x,y,z,yaw,pitch,fov"
import sys,os,json,cv2,numpy as np
sys.path.insert(0,os.getcwd()+'/tools'); import video_match as v
T='/tmp/claude-0/s/948675706019/scratchpad/teachers/c/'; CAM=json.load(open(T+'cams2.json')); FR=T
v.W,v.H=3840,2160
out=sys.argv[1]; os.makedirs(out,exist_ok=True); tag=os.environ.get('TAG','now'); tex=int(os.environ.get('MTEX','1024')); e=v.Engine(T+'eng_'+tag,tex=tex,frames=int(os.environ.get('NFR','6')))
done={}
import glob
def shot(sec):
    if sec in done: return done[sec]
    cam=[float(q) for q in sec[4:].split(',')]+[0]*(7-len(sec[4:].split(','))) if sec.startswith('cam=') else CAM[sec]
    done[sec]=e.shot('s',cam,os.environ.get('PRESET','overcast')).rgb
    return done[sec]
for a in sys.argv[2:]:
    name,sec,*c=a.split(':'); im=shot(sec); film=None if sec.startswith('cam=') else cv2.imread(FR+f'r{sec}.jpg')
    if c: x,y,w,h=[int(q) for q in c[0].split(',')]; im=im[y:y+h,x:x+w]; film=None if film is None else film[y:y+h,x:x+w]
    if os.environ.get('ONLY') or film is None: o=im
    else: o=np.hstack([film,np.full((im.shape[0],6,3),255,np.uint8),im])
    k=float(os.environ.get('MAXW','2400'))/o.shape[1]
    if k<1: o=cv2.resize(o,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{out}/{name}.jpg',o,[1,88]); print(name,o.shape)
e.close(); import shutil; shutil.rmtree(T+'eng_'+tag,ignore_errors=True)
