# film.py with the 640x360 copy as a fallback for late seconds of the tour (video_match, morningside)
import sys,os,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F
_f=F.film
def film(f,s):
    if f=='ph': F.size(3840,2160); return cv2.resize(cv2.imread(S+'userphotos/'+{2:'noco_corner_from_above',4:'noco_plaza_autumn'}[int(s)]+'.jpg'),(3840,2160),interpolation=cv2.INTER_CUBIC)
    p=f'{F.REF}{f}/f_{int(s)//2+1:04d}.jpg'
    if os.path.exists(p): return _f(f,s)
    i=cv2.imread(f'{S}all/f_{int(s)//2+1:04d}.jpg'); F.size(3840,2160); return F.v.undistort(cv2.resize(i,(3840,2160),interpolation=cv2.INTER_CUBIC),F.v.FOV,F.v.K1)
F.film=film
import json,numpy as np
MY=json.load(open(S+'hav2/mycams.json')); _film=film; _cam=F.cam
def film2(f,s):
    q=f'{f}:{s}'; i=_film(f,s)
    if q not in MY: return i
    c=MY[q]['cam']; k=MY[q]['k']; F.size(3840,2160); fo=F.v.focal(c[5]); a,b=np.meshgrid((np.arange(3840)+.5-1920)/fo,(np.arange(2160)+.5-1080)/fo); r=1+k*(a*a+b*b); return cv2.remap(i,(a*r*fo+1920-.5).astype(np.float32),(b*r*fo+1080-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
def cam2(f,s): return MY[f'{f}:{s}']['cam'] if f'{f}:{s}' in MY else _cam(f,s)
F.film=film2; F.cam=cam2
if __name__=='__main__': F.main(sys.argv[1:])
