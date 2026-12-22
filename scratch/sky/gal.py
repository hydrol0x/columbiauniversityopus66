from view import *
def gal(px,preset,out,ev,yaws=(0,90,180,270),pitch=22,w=640,h=360):
    t=[]
    for y in yaws:
        d,uv=dirs([0,0,0,y,pitch,55.5,0],w,h); c=lookup(px,d); im=post(c,ev,preset,uv); im[d[...,2]<0]=30; t.append(im.round().astype(np.uint8))
    cv2.imwrite(out,np.vstack([np.hstack(t[i:i+2]) for i in range(0,len(t),2)])[:,:,::-1])
if __name__=='__main__':
    ims=[]
    for p,e in (('golden',-.35),('clear',-.25),('dusk',-.85),('summer',-.4)):
        if len(sys.argv)>1 and p not in sys.argv[1:]: continue
        o=oldsky(p); l=np.log2(np.maximum(o[100:400]@[.2126,.7152,.0722],1e-4)).mean(); px,_=sky2(p+'.pak'); gal(px,p,f'new_{p}.jpg',2**(-l+e)); a=cv2.imread(f'new_{p}.jpg'); ims.append(a if len(sys.argv)==2 else cv2.resize(a,None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA))
    if len(ims)==4: ims=[np.hstack(ims[:2]),np.hstack(ims[2:])]
    cv2.imwrite('new_all.jpg',np.vstack(ims))
