# film.py with the 640x360 copy as a fallback for late seconds of the tour (video_match, morningside)
import sys,os,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F
_f=F.film
def film(f,s):
    p=f'{F.REF}{f}/f_{int(s)//2+1:04d}.jpg'
    if os.path.exists(p): return _f(f,s)
    i=cv2.imread(f'{S}all/f_{int(s)//2+1:04d}.jpg'); F.size(3840,2160); return F.v.undistort(cv2.resize(i,(3840,2160),interpolation=cv2.INTER_CUBIC),F.v.FOV,F.v.K1)
F.film=film
if __name__=='__main__': F.main(sys.argv[1:])
