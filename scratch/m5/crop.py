import cv2,numpy as np,os,sys
D='/tmp/claude-0/s/948675706019/scratchpad/m5/R/'; L=lambda n:cv2.imread(D+n+('.png' if os.path.exists(D+n+'.png') else '.jpg'))
def lab(a,t): a=a.copy(); cv2.rectangle(a,(0,0),(11*len(t)+12,24),(0,0,0),-1); cv2.putText(a,t,(6,18),0,.55,(255,255,255),1,16); return a
m=sys.argv[1]; C={'cwalk':(1100,720),'lawn':(1300,900),'paul':(1180,640)}
cv2.imwrite(D+f'../crop_{m}.png',np.vstack([np.hstack([lab(L(f'{v}_{t}')[y:y+420,x:x+640],n) for t,n in (('ref','64 samples'),(f'full_{m}','every pixel'),(f'half_{m}','half the pixels'))]) for v,(x,y) in C.items()]))
