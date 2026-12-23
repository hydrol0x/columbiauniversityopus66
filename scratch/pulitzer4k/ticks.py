"""ticks.py OUT VIEW U V W H SC  x0,y0,z0,x1,y1,z1,step,label:axis ...  film crop with ticks at world points along lines"""
import sys; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path.insert(0,S)
import film,cv2,numpy as np
o,q=sys.argv[1:3]; U,V_,W,H=map(int,sys.argv[3:7]); sc=float(sys.argv[7]); f,s=film.view(q); film.size(3840,2160); c=film.cam(f,s); im=cv2.resize(film.film(f,s)[V_:V_+H,U:U+W],None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
for a in sys.argv[8:]:
    p=a.split(','); v=list(map(float,p[:7])); A=np.array(v[:3]);B=np.array(v[3:6]); n=int(round(np.linalg.norm(B[:2]-A[:2])/v[6])); col=eval(p[7]) if len(p)>7 else (0,255,255)
    for k in range(n+1):
        P=A+(B-A)*k/n; uv,d=film.v.project(P[None],c); 
        if d[0]<.1: continue
        x,y=(uv[0][0]-U)*sc,(uv[0][1]-V_)*sc; cv2.circle(im,(int(x),int(y)),3,(0,255,255),-1); 
        if k%2==0: cv2.putText(im,f'{P[0]:.1f}',(int(x)+3,int(y)-4),0,.42,(0,0,0),3); cv2.putText(im,f'{P[0]:.1f}',(int(x)+3,int(y)-4),0,.42,(0,255,255),1)
cv2.imwrite(o,im,[1,92])
