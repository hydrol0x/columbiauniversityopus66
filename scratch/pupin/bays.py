import numpy as np
p=np.load('pupin/pts.npy'); x,y,z=p[:,0],p[:,1],p[:,2]
def near(z0s,d): return np.any([abs(z-q)<d for q in z0s],0)
def hist(n,v,m,a,b,st):
    c,e=np.histogram(v[m],np.arange(a,b+st,st)); print(n,m.sum()); mx=c.max()
    for i in range(0,len(c),40): print('  %.1f '%e[i],''.join(' .:-=+*#%@'[min(9,int(9*k/mx+.99))] for k in c[i:i+40]))
    # periodicity
    s=v[m]; best=[]
    for P in np.arange(2.4,4.2,.02): 
        w=np.exp(2j*np.pi*s/P); best.append((abs(w.mean()),P,(np.angle(w.mean())/(2*np.pi)*P)%P))
    best.sort(reverse=True); print('   period',[(round(a,2),round(b,2),round(c,2)) for a,b,c in best[:3]])
sill=[54.6,58.12,61.62,65.12]
hist('S main sills',x,(y>182)&(y<183.6)&near(sill,.12),-77,-48,.25)
hist('S W',x,(y>179)&(y<180.8)&(x<-76)&near(sill,.12),-91,-76,.25); hist('S E',x,(y>179)&(y<180.8)&(x>-49)&near(sill,.12),-49,-34,.25)
ns=[44.03,54.6,58.12,61.65,65.15]
hist('N all',x,(y>198)&(y<200)&near(ns,.12),-92,-34,.25)
hist('N low 44',x,(y>198)&(y<200)&near([44.03,42.67],.12),-92,-34,.25)
hist('N 40.6',x,(y>198)&(y<200.5)&near([40.6],.12),-92,-34,.25)
hist('N 37.1',x,(y>198)&(y<200.5)&near([37.1],.15),-92,-34,.25)
hist('N 39.85',x,(y>198)&(y<200.5)&near([39.85],.12),-92,-34,.25)
hist('N 75.6',x,(y>198)&(y<200)&near([75.65],.12),-92,-34,.25)
hist('E sills',y,(x>-35.6)&(x<-34)&near(sill,.12),179,200,.25); hist('W sills',y,(x>-91.5)&(x<-89.7)&near(sill,.12),179,200,.25)
# N wall recessed points (inside glass): y smaller than wall
S=[44.03,47.6,51.1,54.6,58.12,61.65,65.15,68.6,71.1,72.0,75.65]
hist('E wide',y,(x>-35.7)&(x<-34.6)&(z>52)&(z<67),179,200,.25); hist('E inside',y,(x>-36.5)&(x<-35.12)&(z>47.8)&(z<78),179,200,.25)
hist('W inside',y,(x>-90.5)&(x<-89)&(z>41)&(z<78),179,200,.25)
hist('N pav inside',x,(y>197.8)&(y<198.9)&(z>52)&(z<67)&((x<-77)|(x>-48.5)),-92,-34,.25)
hist('N main inside',x,(y>197.4)&(y<198.62)&(z>52)&(z<67)&(x>-77)&(x<-48.5),-92,-34,.25)
hist('N inside 41-47',x,(y>197.4)&(y<198.75)&(z>41)&(z<47.3),-92,-34,.25)
hist('N inside 36-40.5',x,(y>197.4)&(y<198.9)&(z>36.3)&(z<40.5),-92,-34,.25)
for zz in range(36,51): 
    m=(y>198.2)&(y<200.6)&(x>-90)&(x<-36)&(z>=zz)&(z<zz+1); print(zz,m.sum(),np.percentile(y[m],[5,25,50,75,95]).round(2))
