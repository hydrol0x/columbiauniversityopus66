from g import *
from scipy.signal import find_peaks
def prof(q,ax,fixed,z0,z1,a,b,step=.02,n=60):   # average along z of thin-bright filter; ax 'y': plane x=fixed; 'x': plane y=fixed
    g=cv2.cvtColor(img(q),cv2.COLOR_BGR2GRAY).astype(np.float32); c=cam(q); t=np.arange(a,b,step); acc=np.zeros(len(t)); m=0
    for z in np.linspace(z0,z1,n):
        P=np.stack([np.full(len(t),fixed),t,np.full(len(t),z)],1) if ax=='y' else np.stack([t,np.full(len(t),fixed),np.full(len(t),z)],1)
        uv,d=v.project(P,c); s=cv2.remap(g,uv[:,0].astype(np.float32)[None],uv[:,1].astype(np.float32)[None],cv2.INTER_LINEAR)[0]; s=cv2.GaussianBlur(s[None],(0,0),1.5)[0]-cv2.GaussianBlur(s[None],(0,0),12)[0]; acc+=np.clip(s,-20,25); m+=1
    return t,acc/m
def zprof(q,ax,fixed,a,b,z0,z1,step=.02,n=80):
    g=cv2.cvtColor(img(q),cv2.COLOR_BGR2GRAY).astype(np.float32); c=cam(q); t=np.arange(z0,z1,step); acc=np.zeros(len(t))
    for y in np.linspace(a,b,n):
        P=np.stack([np.full(len(t),fixed),np.full(len(t),y),t],1) if ax=='y' else np.stack([np.full(len(t),y),np.full(len(t),fixed),t],1)
        uv,d=v.project(P,c); s=cv2.remap(g,uv[:,0].astype(np.float32)[None],uv[:,1].astype(np.float32)[None],cv2.INTER_LINEAR)[0]; s=cv2.GaussianBlur(s[None],(0,0),1.5)[0]-cv2.GaussianBlur(s[None],(0,0),12)[0]; acc+=np.clip(s,-20,25)
    return t,acc/n
def pk(t,a,d,h): i,_=find_peaks(a,distance=int(d/.02),prominence=h); return np.round(t[i],2)
if __name__=='__main__':
    XG,YG,YH,XC=-97.37,138.73,172.76,-104.97
    for q,z0,z1 in [('drone1:184',66,84),('feb21:576',72,95),('tour:526',76,97),('kid:938',62,70)]:
        t,a=prof(q,'y',XG,z0,z1,138.3,173.3); p=pk(t,a,.8,2.5); print(q,len(p),p,np.round(np.diff(p),2))
    for q,z0,z1 in [('drone1:184',62,84),('drone2:108',84,98)]:
        t,a=prof(q,'x',YG,z0,z1,-105.6,-97); p=pk(t,a,.6,2); print(q,'S',len(p),p,np.round(np.diff(p),2))
    for q,a0,b0 in [('drone1:184',140,170),('feb21:576',150,172),('tour:526',150,172),('kid:938',142,165)]:
        t,a=zprof(q,'y',XG,a0,b0,58.6,99.6 if q[0]!='d' else 86); p=pk(t,a,.25,2.5); print(q,'z',len(p),p)
    t,a=zprof('drone2:108','x',YG,-104.5,-98,80,99.6); print('d2 z',pk(t,a,.25,2.5))
