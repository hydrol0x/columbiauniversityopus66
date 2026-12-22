import cv2,numpy as np
F='/tmp/claude-0/s/948675706019/scratchpad/fountain/'
def L(p,x,y,w,h,W,t):
    i=cv2.imread(p); 
    if i is None: print('missing',p); return None
    i=i if i.shape[1]==3840 else cv2.resize(i,(3840,2160)); c=i[y:y+h,x:x+w]; c=cv2.resize(c,(W,W*h//w),interpolation=cv2.INTER_AREA if w>W else cv2.INTER_CUBIC); cv2.putText(c,t,(10,34),0,1.,(0,0,0),5); cv2.putText(c,t,(10,34),0,1.,(0,255,255),2); return c
V={'south':('tour_206','film 27 Dec 2021',750,850,1500,950),'near':('tour_208','film 27 Dec 2021',0,580,1950,1580),'wall':('tour_206','film 27 Dec 2021',1100,1400,1000,460),'bowl':('tour_208','film 27 Dec 2021',400,560,1000,860),'above':('drone1_300','film 17 Dec 2022',2300,1650,900,700),'north':('drone2_408','film 17 Dec 2022',1000,1100,1000,700),'east_fountain':('feb21_1180','film 20 Feb 2021',0,900,1000,1000)}
for k,(n,t,x,y,w,h) in V.items():
    q=[L(F+f'u_{n}.jpg',x,y,w,h,1200,t),L(F+f'c_{n}_before.jpg',x,y,w,h,1200,'before'),L(F+f'c_{n}_fin.jpg',x,y,w,h,1200,'after')]; q=[a for a in q if a is not None]; cv2.imwrite(F+f'final_{k}.jpg',np.hstack(q),[1,92])
for k in ('low','under'): cv2.imwrite(F+f'final_{k}.jpg',np.hstack([L(F+f'c_{k}_{a}.jpg',0,0,3840,2160,1800,b) for a,b in (('before','before'),('fin','after'))]),[1,92])
cv2.imwrite(F+'final_behind.jpg',L(F+'c_behind_fin.jpg',0,0,3840,2160,2560,'after'),[1,92])
a=cv2.imread(F+'r/octf.jpg')[:,60:1060]; b=cv2.resize(cv2.imread(F+'c_oct_fin.jpg'),(1422,800),interpolation=cv2.INTER_AREA)[:,161:1261]; cv2.putText(a,'film Oct 2023',(10,34),0,1.,(0,255,255),2); cv2.putText(b,'after, June preset (camera set by eye)',(10,34),0,1.,(0,255,255),2); cv2.imwrite(F+'final_running.jpg',np.hstack([a,b]),[1,92])
