# g4k.py OUT SEC U V W zground step : undistorted 4K cut-out with the street grid (metres) on it
import sys,json,numpy as np,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.argv,a=[sys.argv[0]],sys.argv[1:]
sys.path.insert(0,'tools'); import video_match as v
v.FOV,v.K1=55.5,-.08; v.K2=.01; v.W,v.H=3840,2160
s=a[1]; c=json.load(open(S+'refvid/tour.poses.json'))[s]; U,VV,W=map(int,a[2:5]); zg,st=float(a[5]),float(a[6]); H=W*9//16
i=v.undistort(cv2.imread(S+f'refvid/tour/f_{int(s)//2+1:04d}.jpg'),v.FOV,v.K1); x0,y0=U-W//2,VV-H//2; o=1400; k=o/W
F=v.basis(c[3],c[4],c[6]); im=cv2.resize(i[max(0,y0):y0+H,max(0,x0):x0+W],None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); x0,y0=max(0,x0),max(0,y0)
C=np.array(c[:3]); 
def pj(p):
    uv,d=v.project(np.array(p,float),np.array(c)); return uv,d
R=90; cx,cy=round(C[0]/st)*st,round(C[1]/st)*st
for ax in (0,1):
    for g in np.arange(-R,R+st,st):
        t=np.arange(-R,R,.5); P=np.zeros((len(t),3)); P[:,ax]=(cx,cy)[ax]+g; P[:,1-ax]=(cx,cy)[1-ax]+t; P[:,2]=zg; uv,d=pj(P); q=(uv-[x0,y0])*k; col=(0,255,255) if ax==0 else (255,200,0); lab=False
        for j in range(len(t)-1):
            if d[j]>1 and d[j+1]>1 and 0<q[j][0]<im.shape[1] and 0<q[j][1]<im.shape[0]:
                cv2.line(im,tuple(int(z) for z in q[j]),tuple(int(z) for z in q[j+1]),col,1,cv2.LINE_AA)
                if not lab: cv2.putText(im,('x' if ax==0 else 'y')+'%g'%P[j][ax],tuple(int(z) for z in q[j]),0,.5,col,1,cv2.LINE_AA); lab=True
cv2.imwrite(a[0],im,[1,90]); print(c)
