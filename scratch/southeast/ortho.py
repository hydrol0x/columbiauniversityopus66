# ortho.py OUT x0 y0 x1 y1 ppm Z SEC... : plan view made by dropping solved frames on a level (Z number, or 'c' = court rule)
import sys,json,cv2,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
POS=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/southeast'+'/poses.json'))
o=sys.argv[1]; x0,y0,x1,y1,ppm=map(float,sys.argv[2:7]); Z=float(sys.argv[7]); secs=sys.argv[8:]
w,h=int((x1-x0)*ppm),int((y1-y0)*ppm); X,Y=np.meshgrid(x0+(np.arange(w)+.5)/ppm,y1-(np.arange(h)+.5)/ppm); P=np.stack([X,Y,np.full_like(X,Z)],-1).reshape(-1,3)
def one(s):
    cam=POS[s]; im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)); uv,z=v.project(P,cam,v.K1); d=np.linalg.norm(P[:,:2]-np.array(cam[:2]),axis=1)
    ok=(z>.5)&(uv[:,0]>2)&(uv[:,0]<637)&(uv[:,1]>2)&(uv[:,1]<357)&~((uv[:,0]>585)&(uv[:,1]<32)); m=uv.astype(np.float32); r=cv2.remap(im,m[:,0].reshape(h,w),m[:,1].reshape(h,w),cv2.INTER_LINEAR); return r,ok.reshape(h,w),d.reshape(h,w)
out=np.zeros((h,w,3),np.uint8); best=np.full((h,w),1e9)
for s in secs:
    r,ok,d=one(s); m=ok&(d<best); out[m]=r[m]; best[m]=d[m]
out=np.clip(out.astype(float)*1.5,0,255).astype(np.uint8)
PX=lambda x,y:(int((x-x0)*ppm),int((y1-y)*ppm)); st=1 if ppm>=40 else 5 if ppm<25 else 2
for g in range(int(np.ceil(x0/st))*st,int(x1)+1,st): cv2.line(out,PX(g,y0),PX(g,y1),(0,255,255) if g%5==0 else (90,140,90),1); cv2.putText(out,str(g),(PX(g,y1)[0]+2,11),0,.4,(255,255,255),1)
for g in range(int(np.ceil(y0/st))*st,int(y1)+1,st): cv2.line(out,PX(x0,g),PX(x1,g),(0,255,255) if g%5==0 else (90,140,90),1); cv2.putText(out,str(g),(2,PX(x0,g)[1]-2),0,.4,(255,255,255),1)
cv2.imwrite(o,out)
