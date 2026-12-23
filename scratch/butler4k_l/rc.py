# rc.py OUT FILM/NUM x0 y0 w h [scale]: raw film cut with pixel ruler
import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; o,f,x,y,w,h=sys.argv[1:7]; x,y,w,h=map(int,(x,y,w,h)); t=float(sys.argv[7]) if len(sys.argv)>7 else 1
a,b=f.split('/'); i=cv2.imread(f'{S}refvid/{a}/f_{int(b) if a!="png" else 0:04d}.jpg') if a!='png' else cv2.imread(S+'butler4k_l/f/'+b+'.png')
i=cv2.resize(i[y:y+h,x:x+w],None,fx=t,fy=t,interpolation=cv2.INTER_CUBIC)
st=100 if t<=1.5 else 50
for k in range((x+st-1)//st*st,x+w,st):
    u=int((k-x)*t); cv2.line(i,(u,0),(u,8 if k%(st*5) else 16),(0,255,255),1); cv2.putText(i,str(k),(u+2,22),0,.42,(0,255,255),1)
for k in range((y+st-1)//st*st,y+h,st):
    u=int((k-y)*t); cv2.line(i,(0,u),(8 if k%(st*5) else 16,u),(0,255,255),1); cv2.putText(i,str(k),(2,u-2),0,.42,(0,255,255),1)
cv2.imwrite(o,i,[1,94])
