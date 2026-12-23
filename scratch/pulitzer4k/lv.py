import sys; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path[:0]=[S,S+'/pz4k_tools']; sys.argv=['x']
import film,cv2,numpy as np
from ortho import ortho
f,s=film.view('tour:1924'); c=film.cam(f,s); u=film.film(f,s); r=cv2.imread(S+'/pz4k_r/i1/tour_1924.jpg')
for im in (u,r):
    o=ortho(im,c,'S',-136.33,-91.8,-91.2,50.9,52.7,3).astype(float).mean(2).mean(1); o=o-np.convolve(o,np.ones(61)/61,'same'); o=o[40:-40]
    F=np.abs(np.fft.rfft(o*np.hanning(len(o)),8192)); k=np.arange(len(F)); ok=(k>8192*.003/.15)&(k<8192*.003/.04); p=8192*.003/k[ok][np.argmax(F[ok])]; print('pitch',p, 'std',o.std())
    b=ortho(im,c,'S',-136.33,-91.8,-91.2,50.9,52.7,3).reshape(-1,3); print(np.percentile(b,[5,25,50,75,95],axis=0)[:, ::-1].astype(int).tolist())
