# over.py OUT VIEW FLIGHTKEY U0 U1 [cropx y w h]: film with predicted nosings (green) and feet (red), metre marks blue
import sys,json,os; a=sys.argv[1:]; sys.argv=['u']; S='/tmp/claude-0/s/948675706019/scratchpad/'; D=S+'steps4k/'; sys.path.insert(0,D)
import numpy as np,cv2,unroll as U,refit as R; F=U.F; v=U.v
f,s=F.view(a[1]); J=json.load(open(D+'cams.json')); c=J.get(a[1]+'/'+a[2],F.cam(f,s)) if not os.environ.get('ORIG') else F.cam(f,s); im=F.film(f,s).copy(); F.size(3840,2160)
for i in map(int,a[2].split(',')):
    for du,col in ((.05,None),):
        P,g=R.edges(i,float(a[3]),float(a[4]),du); uv,d=v.project(P,c)
        for (x,y),q,dd in zip(uv,g,d):
            if dd>.5 and 0<=x<3840 and 0<=y<2160: cv2.circle(im,(int(x),int(y)),1,(0,255,0) if q>0 else (0,0,255),-1)
if len(a)>5: x,y,w,h=map(int,a[5:9]); im=im[y:y+h,x:x+w]
cv2.imwrite(a[0],im,[1,92])
