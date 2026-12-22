import sys,os,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'
sys.path.insert(0,S); sys.argv=[sys.argv[0]]+sys.argv[1:]
import film as F; v=F.v
MY=S+'noco4k/mine.json'
def cam(q):
    f,s=F.view(q); F.size(3840,2160)
    m=json.load(open(MY)) if os.path.exists(MY) else {}
    return m.get(q) or F.cam(f,s)
def img(q): f,s=F.view(q); return F.film(f,s)
def hit(q,u,w,ax,val,c=None):
    c=c or cam(q); f=v.focal(c[5]); r=np.array([(u-1920)/f,(w-1080)/f,1])@v.basis(c[3],c[4],c[6]); o=np.array(c[:3]); t=(val-o[ax])/r[ax]; return np.round(o+r*t,2)
def lines(o,q,U,V,W,H,L,scale=1.0):
    i=img(q).copy(); c=cam(q)
    for (a,b,col,lab) in L:
        P=np.linspace(np.array(a,float),np.array(b,float),40); uv,d=v.project(P,c)
        for k in range(39):
            if d[k]>.3 and d[k+1]>.3 and np.abs(uv[k]).max()<2e4 and np.abs(uv[k+1]).max()<2e4: cv2.line(i,tuple(np.int32(uv[k])),tuple(np.int32(uv[k+1])),col,2,cv2.LINE_AA)
        if lab:
            for k in range(0,40,3):
                if d[k]>.3 and U-W/2+20<uv[k][0]<U+W/2-80 and V-H/2+30<uv[k][1]<V+H/2-20: cv2.putText(i,lab,tuple(np.int32(uv[k])+[4,-4]),0,.9,(0,0,0),5); cv2.putText(i,lab,tuple(np.int32(uv[k])+[4,-4]),0,.9,col,2); break
    x=int(min(max(0,U-W/2),3840-W)); y=int(min(max(0,V-H/2),2160-H)); j=i[y:y+H,x:x+W]
    if scale!=1: j=cv2.resize(j,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_CUBIC)
    cv2.imwrite(o,j,[1,93])
XW,XE,XG,YS,YN,YG=-117.95,-97.85,-97.2,139.4,199.5,138.75
PY=[YS,147.25,153.7,160.1,166.6,173.1,179.4,185.8,192.3,YN]; PX=[XW,-110.85,-104.45,XE]
R,G,B,Y,C,M=(60,60,255),(60,220,60),(255,120,60),(0,230,255),(255,230,0),(255,0,255)
def east(x=XE): return [((x,y,36),(x,y,104.5),Y,f'{y:.1f}') for y in PY]+[((x,YS,z),(x,YN,z),R,f'{z:.1f}') for z in [47.05]+[53.2+5.7*k for k in range(10)]]
def west(x=XW): return east(x)
def south(y=YS): return [((x,y,36),(x,y,104.5),Y,f'{x:.1f}') for x in PX]+[((XW,y,z),(XE,y,z),R,f'{z:.1f}') for z in [47.05]+[53.2+5.7*k for k in range(10)]]
def rect(o,q,ax,fixed,a0,a1,z0,z1,ppm,flip=False,ticks=True,c=None,im=None):   # square-on picture of a wall; ax 'y': plane x=fixed. flip: horizontal axis runs down (seen from the outside of an east or north wall it must not)
    c=c or cam(q); w=int((a1-a0)*ppm); h=int((z1-z0)*ppm); a=np.linspace(a0,a1,w); z=np.linspace(z1,z0,h)
    if flip: a=a[::-1]
    A,Z=np.meshgrid(a,z); X=np.stack([np.full(A.size,fixed),A.ravel(),Z.ravel()],1) if ax=='y' else np.stack([A.ravel(),np.full(A.size,fixed),Z.ravel()],1)
    uv,d=v.project(X,c); m=(uv.reshape(h,w,2)-.5).astype(np.float32); i=cv2.remap(im if im is not None else img(q),m[...,0],m[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    if ticks:
        for k in range(int(np.ceil(a0)),int(a1)+1): u=int(((a1-k) if flip else (k-a0))*ppm); cv2.line(i,(u,h-1),(u,h-12),(0,255,255),1); cv2.putText(i,str(k),(u+2,h-4),0,.4,(0,255,255),1,cv2.LINE_AA)
        for k in range(int(np.ceil(z0)),int(z1)+1): u=int((z1-k)*ppm); cv2.line(i,(0,u),(12,u),(0,255,255),1); cv2.putText(i,str(k),(2,u-2),0,.4,(0,255,255),1,cv2.LINE_AA)
    cv2.imwrite(o,i,[1,94]); return i
