from pnp import *
import cv2,und
def g(k,z,*p): c=load(k); return [tuple(round(float(q),2) for q in on(a,c,2,z)[:2]) for a in p]
s=960/908
print('1820 pale/brick',g(1820,40.05,(5*s,408*s),(230*s,402*s),(400*s,390*s),(520*s,384*s)))
print('1820 bins',g(1820,40.05,(345*s,370*s),(378*s,370*s),(412*s,370*s),(65*s,408*s),(280*s,400*s)))
ims=[und.und(k)[:, :] for k in (1812,1820)]
cv2.imwrite('z.jpg',np.vstack([cv2.resize(i,(1280,720)) for i in ims]))
im=und.und(1960); h,w=im.shape[:2]; print(w,h); cv2.imwrite('z2.jpg',cv2.resize(im[int(.08*h):int(.42*h),int(.2*w):int(.8*w)],None,fx=1800/(.6*w),fy=1800/(.6*w),interpolation=cv2.INTER_CUBIC))
