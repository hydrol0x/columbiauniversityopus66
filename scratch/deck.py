import sys; sys.path[:0]=['/tmp/claude-0/s/948675706019/scratchpad/w_brick']; sys.argv=['x']; import vk,cv2,numpy as np,math; v=vk.v; S=vk.S
def flat(src,x0,y0,x1,y1,z,mm=10):
    n,s,c,p,cam=next(iter([(a,src,b,d,e) for a,_,b,d,e in vk.views(tmp(src))])); w,h=int((x1-x0)*1000/mm),int((y1-y0)*1000/mm); yy,xx=np.mgrid[0:h,0:w]
    if src.startswith('photo:'): i=src[6:]; im=cv2.imread(S+'ownphotos/img/'+vk.J[int(i)][1]); H,W=im.shape[:2]; f=((W*9/16) if vk.A[i]['fit']=='w' else H)/2/math.tan(math.radians(cam[5])/2)
    else: a,q=vk.film.view(src); im=vk.fl(a,q); H,W=im.shape[:2]; f=H/2/math.tan(math.radians(cam[5])/2)
    P=np.stack([x0+xx*mm/1000,y1-yy*mm/1000,np.full(xx.shape,z)],-1); D=(P-np.array(cam[:3]))@v.basis(cam[3],cam[4],cam[6] if len(cam)>6 else 0).T; m=np.stack([D[...,0]/D[...,2]*f+W/2-.5,D[...,1]/D[...,2]*f+H/2-.5],-1).astype(np.float32); m[D[...,2]<.3]=-1; return cv2.remap(im,m[...,0],m[...,1],cv2.INTER_CUBIC)
def tmp(s): open('/tmp/claude-0/s/948675706019/scratchpad/sun_private/t.txt','w').write('a '+s+'\n'); return S+'sun_private/t.txt'
if __name__=='__main__':
    B=(-66,131,-38,180); T=[]
    for s in ('photo:36','photo:15','tour:500','tour:522'):
        i=flat(s,*B,47.4,40); cv2.putText(i,s,(10,30),0,.8,(0,0,255),2)
        for y in range(140,180,10): cv2.putText(i,str(y),(2,int((180-y)*25)),0,.5,(0,255,255),1)
        T.append(i)
    cv2.imwrite(S+'sun_private/deck.jpg',np.hstack(T))
    cv2.imwrite(S+'sun_private/deck2.jpg',np.hstack([flat('photo:36',-60,133,-50,143,47.4,10),flat('photo:15',-64,171.5,-54,181.5,47.4,10)]))
