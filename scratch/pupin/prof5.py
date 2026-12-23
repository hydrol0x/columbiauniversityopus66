import numpy as np
p=np.load('pupin/pts.npy')
def led(n,m,z0,z1,th=2.2,st=.05):
    z=p[m,2]; c,e=np.histogram(z,np.arange(z0,z1,st)); s=np.convolve(c,np.ones(31)/31,'same'); o=[]
    for i in range(1,len(c)-1):
        if c[i]>=4 and c[i]>th*(s[i]+.8): o.append('%.2f(%d)'%(e[i]+st/2,c[i]))
    print(n,' '.join(o))
x,y=p[:,0],p[:,1]
led('S pavs',(y>179)&(y<180.6)&(((x>-90)&(x<-77.5))|((x>-48)&(x<-36))),46,80)
led('S main',(y>182)&(y<183.6)&(((x>-76)&(x<-67.6))|((x>-57)&(x<-49.5))),46,80)
led('N main',(y>198)&(y<200)&(x>-76)&(x<-50),36,80)
led('N pavs',(y>198.3)&(y<200.3)&(((x>-90)&(x<-77.5))|((x>-48)&(x<-36))),36,80)
led('E',(x>-35.6)&(x<-33.8)&(y>179)&(y<186),46,80); led('W',(x>-92)&(x<-90)&(y>180)&(y<198),36,80)
