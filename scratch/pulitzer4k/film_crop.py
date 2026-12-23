"""film_crop.py OUT SEC U0 V0 W H [K]: a piece of the film with a pixel ruler"""
import sys; sys.path[:0]=['..','../pz4k_tools']; import film,pzfix,cv2
o,s,u,v,w,h=sys.argv[1:7]; u,v,w,h=map(int,(u,v,w,h)); k=float(sys.argv[7]) if len(sys.argv)>7 else 1
f,s=film.view('tour:'+s); i=film.film(f,s)[v:v+h,u:u+w]; i=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
st=100 if k>=1 else 200
for x in range((u//st+1)*st,u+w,st): p=int((x-u)*k); cv2.line(i,(p,0),(p,12),(0,255,255),2); cv2.putText(i,str(x),(p+3,24),0,.5,(0,255,255),1)
for y in range((v//st+1)*st,v+h,st): p=int((y-v)*k); cv2.line(i,(0,p),(12,p),(0,255,255),2); cv2.putText(i,str(y),(14,p+5),0,.5,(0,255,255),1)
cv2.imwrite(o,i)
