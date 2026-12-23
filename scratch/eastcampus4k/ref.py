# refine other cameras by matching the rectified tower wall and low wall with those of 1114
import cv2,json,numpy as np,sys
from scipy.optimize import least_squares
import rect; from rect import west,C
from proj import px,P
pp=24
PL=[(265.9,47,-22,70.5,104.6),(232.85,40,-12.5,56,63)]
def refine(s,it=5):
    if str(s) not in C: C[str(s)]=list(P[str(s)])
    for k in range(it):
        X=[];U=[]; rad=[90,60,30,20,14,12,10][min(k,6)]
        for pl in PL:
            a=cv2.cvtColor(west(1114,pl[0],*pl[1:],pp),6); b=west(s,pl[0],*pl[1:],pp); m=b.max(2)>0; b=cv2.cvtColor(b,6); w=110 if pl[0]>250 else 90; h=w
            for v in range(rad+5,a.shape[0]-h-rad-5,45) if a.shape[0]>h+2*rad+10 else [max(0,(a.shape[0]-h)//2)]:
                for u in range(rad+5,a.shape[1]-w-rad-5,60):
                    hh=min(h,a.shape[0]-v); t=a[v:v+hh,u:u+w]; 
                    if t.std()<9: continue
                    v0=max(0,v-rad); q=b[v0:v+hh+rad,u-rad:u+w+rad]
                    if not m[v:v+hh,u:u+w].all(): continue
                    r=cv2.matchTemplate(q,t,cv2.TM_CCOEFF_NORMED); _,mx,_,(mu,mv)=cv2.minMaxLoc(r)
                    if mx<.62: continue
                    du,dv=mu-rad,mv-(v-v0); cu,cv_=u+w/2,v+hh/2
                    X.append((pl[0],pl[1]-cu/pp,pl[4]-cv_/pp)); U.append(px(C[str(s)],(pl[0],pl[1]-(cu+du)/pp,pl[4]-(cv_+dv)/pp))[0])
        if len(X)<8: print(s,'too few',len(X)); return
        X=np.array(X);U=np.array(U); c0=np.array(C[str(s)]); sig=np.array([2,2,.5,4,4,.5,1.5])
        f=lambda q: np.concatenate([np.clip(px(c0+q,X)-U,-60,60).ravel()/2,q/sig]); q=least_squares(f,np.zeros(7),loss='soft_l1').x; C[str(s)]=(c0+q).tolist(); e=np.linalg.norm(px(c0+q,X)-U,axis=1)
    print(s,len(X),'median px',np.median(e).round(2),np.round(C[str(s)],3))
for s in sys.argv[1:]: refine(int(s))
json.dump(C,open('cams.json','w'))
