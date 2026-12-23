from up import *
F.lens('tour'); F.size(3840,2160); cam=np.load('cam1606.npy').tolist()
def on(uv,ax,val):
    f=v.focal(55.5); fr=v.basis(cam[3],cam[4],cam[6]); o=np.array(cam[:3]); d=np.array([(uv[0]-1920)/f,(uv[1]-1080)/f,1.])@fr; return o+d*(val-o[ax])/d[ax]
X4=lambda p:(1500+p[0]/2.4,310+p[1]/2.4); X5=lambda p:(1560+p[0]/1.9,570+p[1]/1.9); X6=lambda p:(820+p[0]/1.9,1380+p[1]/1.9)
