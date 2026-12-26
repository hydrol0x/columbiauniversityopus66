# which place of the model's skin each of MediaPipe's 478 points means: side A's heads drawn from many sides, looked at by MediaPipe, brought back through the picture places
from model import *; import see, time
tri,b=sheet(2048); S=[]; t0=time.time()
for n in ('arjun','jiwon','kwame','rosa','samira','tobin'):
    h=Head(FA+n+'.bin',FA+n+'_c.jpg',FA+n+'_n.jpg'); h.b.look[1:3]*=.6
    for (yaw,pit,dist,fov) in ((0,0,.9,22),(14,3,.7,28),(-14,3,.7,28),(27,0,.9,22),(-27,0,.9,22),(0,12,.9,22),(0,-12,.9,22),(8,-6,.5,40),(-8,6,.5,40)):
        for mien in ({},{'jawOpen':.35},{'mouthSmileLeft':.6,'mouthSmileRight':.6}):
            if mien and abs(yaw)>20: continue
            M,e=view(yaw,pit,dist,fov); a=b8(srgb(draw(h,M,e,(512,512),mien=mien,light='neutral')[...,:3]*1.25)); q=see.points(a)
            if q is None: print('none',n,yaw,pit); continue
            uv=draw(h,M,e,(512,512),mien=mien,ss=1,mode=1); on=uv[...,3]>0; P=q[0]; R=np.full((478,4),np.nan)
            for k in range(478):
                x,y=P[k,0]-.5,P[k,1]-.5; x0,y0=int(round(x)),int(round(y)); w=on[max(0,y0-7):y0+8,max(0,x0-7):x0+8]
                if not w.any(): continue
                yy,xx=np.nonzero(w); yy=yy+max(0,y0-7); xx=xx+max(0,x0-7); d=np.hypot(xx-x,yy-y); j=d.argmin()
                if d[j]<7: R[k]=[uv[yy[j],xx[j],0],uv[yy[j],xx[j],1],d[j],abs(yaw)]
            S.append(R)
S=np.array(S); print(S.shape,time.time()-t0); np.save(L+'w/calib_raw.npy',S)
