# comp.py OUT.jpg VIEW U V W H TAG...: film | tags side by side (or below each other when wide); no render
import sys,os,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; src=open(S+'film.py').read(); exec(src.split("\ndef main(")[0])
o,q=sys.argv[1:3]; U,V,w,h=map(int,sys.argv[3:7]); f,s=view(q); I=[film(f,s)]+[cv2.imread(f'{S}edging/r/{t}_{f}_{s}.jpg') for t in sys.argv[7:]]
x=min(max(0,U-w//2),3840-w); y=min(max(0,V-h//2),2160-h); I=[i[y:y+h,x:x+w] for i in I]; k=min(1,1900/(w*len(I))) if w/h<1.7 else min(1,1500/w); I=[cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) for i in I]
b=np.zeros((I[0].shape[0],6,3),np.uint8) if w/h<1.7 else np.zeros((6,I[0].shape[1],3),np.uint8); L=[]
for i in I: L+= [i,b]
cv2.imwrite(S+'edging/'+o,(np.hstack if w/h<1.7 else np.vstack)(L[:-1]),[1,93])
