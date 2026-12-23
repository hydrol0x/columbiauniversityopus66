# pr.py OUT VIEW ZOOM film:x,y,w,h ours:x,y[,w,h] [DIR]: film above ours at free crops
import cv2,sys,numpy as np
W='/tmp/claude-0/s/948675706019/scratchpad/avcourt/'; o,q,z,fa,fb=sys.argv[1:6]; D=sys.argv[6] if len(sys.argv)>6 else 'r2'; f,s=q.split(':'); z=float(z)
a=cv2.imread(f'{W}film/{f}_{int(s):04d}.jpg'); b=cv2.imread(f'{W}{D}/{f}_{int(s):04d}.jpg'); x,y,w,h=map(int,fa.split(',')); r=list(map(int,fb.split(','))); r+= [w,h][len(r)-2:] if len(r)<4 else []
G=lambda i,x,y,ww,hh: cv2.resize(i[max(y,0):y+hh,max(x,0):x+ww],(int(w*z),int(h*z)),interpolation=cv2.INTER_CUBIC)
c=[G(a,x,y,w,h),G(b,*r)]; cv2.imwrite(W+'c/'+o+'.jpg',(np.vstack if w>h else np.hstack)(c))
