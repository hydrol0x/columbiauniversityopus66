import numpy as np
A=np.load('pts.npy'); x,y,z=A[:,0],A[:,1],A[:,2]
def P(q,p=(5,25,50,75,95)): return np.round(np.percentile(q,p),2) if len(q) else None
# belt ledges on wings: z histogram of points in front of the walls
for nm,s in (('H wing N W',(y>-156)&(y<-146)&(x>97.8)&(x<98.45)),('H wing S W',(y>-186)&(y<-176)&(x>97.8)&(x<98.45)),('W wing N W',(y>-206)&(y<-196)&(x>97.6)&(x<98.4)),('W wing S W',(y>-236.5)&(y<-226.5)&(x>97.6)&(x<98.4)),('H N side',(x>100)&(x<116)&(y>-144.75)&(y<-144.0)),('W S side',(x>100)&(x<116)&(y<-237.4)&(y>-238.1)),('E side H',(x>117.35)&(x<118.1)&(y<-146)&(y>-186)),('E side W',(x>117.3)&(x<118.1)&(y<-196)&(y>-236)),('main',(x>104.6)&(x<105.15)&(y<-158)&(y>-174)),('mainW',(x>104.6)&(x<105.0)&(y<-208.5)&(y>-224.5))):
    h,e=np.histogram(z[s],np.arange(39,69,.1)); k=[i for i in range(len(h)) if h[i]>=max(4,h.max()*.16) and e[i]>42]; print(nm,s.sum(),' '.join('%.1f:%d'%(e[i],h[i]) for i in k))
s=(x>98.55)&(x<99.2)&(y<-162)&(y>-170)&(z>46.5)&(z<48.5)
for a in np.arange(-168.5,-163.2,.25): q=z[s&(y>=a)&(y<a+.25)]; print(round(a+.125+165.9,2),np.round(np.sort(q),2))
