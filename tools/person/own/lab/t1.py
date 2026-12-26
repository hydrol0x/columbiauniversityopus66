from gl import *
import time
R=[]
for n in ('arjun','jiwon','kwame','rosa','samira','tobin'):
    h=Head(FA+n+'.bin',FA+n+'_c.jpg',FA+n+'_n.jpg'); t=time.time(); R.append(np.vstack([b8(srgb(draw(h,*view(y,0),(420,420))[...,:3])) for y in (0,40)])); print(n,time.time()-t)
cv2.imwrite(L+'v.jpg',np.hstack(R)[...,::-1])
