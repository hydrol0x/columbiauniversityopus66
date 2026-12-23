# cmp.py DIR SEC... -> cmp_SEC.jpg: undistorted frame | render (same lens), stacked with a blink-able overlay
import cv2,sys,numpy as np
from und import und
def cmp(d,sec,scale=1.5,out=None):
    und(sec,0,0,640,360,scale,0,'u/_t.jpg'); a=cv2.imread('u/_t.jpg'); b=cv2.imread(f'{d}/f{sec}.jpg'); b=cv2.resize(b,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA); cv2.imwrite(out or f'u/c{sec}.jpg',np.vstack([a,b]),[1,90])
if __name__=='__main__':
    for s in sys.argv[2:]: cmp(sys.argv[1],int(s))
