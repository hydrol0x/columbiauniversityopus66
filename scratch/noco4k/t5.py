from g import *
def per(q,ax,fx,a,z0,z1,name,wd=.6,vert=True,rng=(.1,.45)):
    ppm=200; i=rect('/tmp/x.jpg',q,ax,fx,a-wd/2,a+wd/2,z0,z1,ppm,ticks=False); g=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype(float)
    best=[]
    for x in range(0,g.shape[1],6):
        s=g[:,x]; s=s-cv2.GaussianBlur(s[:,None],(0,0),ppm*.25)[:,0]; s*=np.hanning(len(s)); F=np.abs(np.fft.rfft(s,16384)); f=np.fft.rfftfreq(16384,1/ppm); m=(f>1/rng[1])&(f<1/rng[0]); k=np.argmax(F*m); best.append(1/f[k])
    print(name,'period m',np.round(np.median(best),3),np.round(np.percentile(best,[20,80]),3))
E1=-98.0;W1=-117.9;S1=139.63
per('drone1:184','y',E1,176.0,59.3,61.5,'fins E c5c6 low');per('drone1:184','y',E1,142.5,55.8,58.6,'fins E south truss'); per('feb21:576','y',E1,175,76.3,79.5,'E Z'); per('feb21:576','y',E1,177.5,90,92.5,'E'); per('kid:938','y',E1,150,56.2,58.6,'truss1'); per('kid:938','y',E1,155.3,53.9,57,'truss2');per('kid:938','y',E1,144,55.8,58.6,'truss0')
per('drone2:112','y',W1,176,95,98.3,'W fins'); per('drone2:112','y',W1,163,89.8,92.6,'W fins2'); per('drone2:108','x',S1,-114,96,98.4,'S fins'); per('drone2:108','x',S1,-107,101.5,104.1,'S fins2')
per('drone2:112','y',W1,170,96.1,98.4,'W louvre up'); per('drone2:112','y',W1,163,96.1,98.4,'W louvre up'); per('drone2:112','y',W1,157,85,87,'W louvre up'); per('drone2:112','y',W1,163,93.4,94.5,'W low',rng=(.08,.3)); per('drone2:112','y',W1,157,88,89,'W low',rng=(.08,.3))
per('drone2:108','x',S1,-114,90.3,92.6,'S up');per('drone2:108','x',S1,-108,96,98.4,'S up');per('drone2:108','x',S1,-108,93.4,94.5,'S low',rng=(.08,.3))
per('feb21:576','y',E1,176,95.9,98.4,'E up');per('feb21:576','y',E1,182,90,92.7,'E up');per('feb21:576','y',E1,176,93.4,94.6,'E low',rng=(.08,.3))
