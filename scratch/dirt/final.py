# final.py: film | before | after, for the hand-over
import cv2,numpy as np,os
D='/tmp/claude-0/s/948675706019/scratchpad/dirt/'; RV='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
def lab(i,t): i=i.copy(); cv2.rectangle(i,(0,0),(12+len(t)*12,30),(0,0,0),-1); cv2.putText(i,t,(6,22),0,.62,(0,255,255),2,cv2.LINE_AA); return i
def raw(f,s,u,v,w): i=cv2.imread(f'{RV}{f}/f_{s//2+1:04d}.jpg'); h=w*9//16; x=min(max(0,u-w//2),3840-w); y=min(max(0,v-h//2),2160-h); return cv2.resize(i[y:y+h,x:x+w],(960,540),interpolation=cv2.INTER_AREA)
S=lambda p:cv2.resize(cv2.imread(p),(960,540),interpolation=cv2.INTER_AREA)
def row(n,a,b,c): 
    sep=np.full((a.shape[0],8,3),255,np.uint8); cv2.imwrite(D+f'final_{n}.jpg',np.hstack([a,sep,b,sep,c]),[1,92]); print('final_%s.jpg'%n)
for k in ('tour_328','tour_384','tour_484','tour_574','kid_890','kid_134','tour_236','tour_722'):      # ground seen square on, 4 mm a pixel, half size
    a,b=cv2.imread(D+f'off3/{k}.jpg'),cv2.imread(D+f'on3/{k}.jpg')
    if a is None or b is None: print('no',k); continue
    w=(a.shape[1]-8)//2; h=a.shape[0]; row('ground_'+k,lab(a[:,:w],'film '+k.replace('_',' ')+' s'),lab(a[:,w+8:],'before'),lab(b[:,w+8:],'after'))
s3=cv2.imread(D+'s3.jpg'); old={'oct_cw':s3[:540,:960],'nov_cw':s3[540:1080,960:]}
for n,new,film,t in (('leaves_october','b3/oct_cw',raw('oct23',2222,1900,1700,1900),'film oct23 2222 s'),('leaves_november','b3/nov_cw',raw('oct23',2222,1900,1700,1900),'film oct23 2222 s')):
    if os.path.exists(D+new+'.jpg'): row(n,lab(film,t),lab(old[n.split('_')[1][:3]+'_cw'],'before, '+n.split('_')[1]),lab(S(D+new+'.jpg'),'after'))
for n,v,film,t in (('winter_brick','feb_buell',raw('feb21',398,900,1300,1500),'film feb21 419th frame'),('winter_hexagons','feb_cw',raw('feb21',1224,200,1500,1170),'film feb21 613th frame'),('drying_concrete','h_mudd',raw('feb21',544,1900,1080,1940),'film feb21 273rd frame')): pass
