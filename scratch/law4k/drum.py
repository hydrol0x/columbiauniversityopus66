import sys,numpy as np
sys.path.insert(0,'.'); import film as F; v=F.v
def ray(q,px):
    f,s=F.view(q); F.size(3840,2160); c=F.cam(f,s); o=np.array(c[:3]); P=v.unproject(np.array([px],float),np.array([50.]),c)[0]; d=P-o; return o,d/np.linalg.norm(d)
def onplane(q,px,z0,zy,y0):       # z = z0 + zy*(y-y0)
    o,d=ray(q,px); t=(z0+zy*(o[1]-y0)-o[2])/(d[2]-zy*d[1]); return (o+d*t).round(2)
k=900/960
A=[(203,375),(212,395),(240,410),(300,415),(345,410),(388,400)]; B=[(325,465),(345,500),(420,522),(500,512),(602,497)]
print('base'); 
for a in A: print('256',onplane('drone1:256',(2000+a[0]*k,1000+a[1]*k),48.42,0,0))
for a in B: print('260',onplane('drone1:260',(2000+a[0]*k,1100+a[1]*k),48.42,0,0))
sl=-(56.33-54.27)/12.76
print('rim')
for a in [(237,205),(265,235),(330,220),(420,175),(497,110),(470,75),(400,80),(320,115),(265,155)]: print('256',onplane('drone1:256',(2000+a[0]*k,1000+a[1]*k),54.35,sl,-74.33))
for a in [(372,190),(400,262),(470,250),(560,215),(650,160),(725,95),(690,45),(620,28),(520,60),(440,110)]: print('260',onplane('drone1:260',(2000+a[0]*k,1100+a[1]*k),54.35,sl,-74.33))
print('wall')
def meet(a,b):
    o,d=ray('drone1:256',(2280+a[0]*340/960,1340+a[1]*340/960)); p,e=ray('drone1:260',(2460+b[0]*340/960,1540+b[1]*340/960))
    A=np.array([d,-e]).T; t=np.linalg.lstsq(A,p-o,rcond=None)[0]; X,Y=o+d*t[0],p+e*t[1]; return ((X+Y)/2).round(2),round(float(np.linalg.norm(X-Y)),2)
for n,a,b in [('pier NW top',(168,218),(257,298)),('pier NE top',(110,203),(155,268)),('wing end front',(425,85),(570,62)),('wing end inner',(350,88),(480,75)),('NE base',(135,290),(190,400))]: print(n,*meet(a,b))
print('plane')
for n,a,b in [('pier NW top',(168,218),(257,298)),('pier NE top',(110,203),(155,268)),('wing end front',(425,85),(570,62)),('wing end inner',(350,88),(480,75))]:
    for z in (49.2,49.45,49.7): print(n,z,onplane('drone1:256',(2280+a[0]*340/960,1340+a[1]*340/960),z,0,0),onplane('drone1:260',(2460+b[0]*340/960,1540+b[1]*340/960),z,0,0))
