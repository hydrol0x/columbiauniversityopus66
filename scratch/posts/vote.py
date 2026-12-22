# vote.py OUT x0 y0 x1 y1 [hlo hhi] : lit globes of all posed frames voted onto the plan
import sys,cv2,numpy as np,post as p
import scipy.ndimage as nd
def blobs(s):
    im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(s//2+1)).astype(np.float32); im[:28,585:]=0; g=im.max(2); b=cv2.morphologyEx(g,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27))); h=g-b; m=(h>55)&(g>200)&(im[:,:,2]>=im[:,:,0]-14); L,n=nd.label(m); o=[]
    for k,sl in enumerate(nd.find_objects(L)):
        hh,ww=sl[0].stop-sl[0].start,sl[1].stop-sl[1].start; a=(L[sl]==k+1).sum()
        if a<4 or hh>40 or ww>30 or ww>2.0*hh+2 or hh>2.6*ww+2 or a<.45*hh*ww: continue
        o.append(((sl[1].start+sl[1].stop-1)/2,(sl[0].start+sl[0].stop-1)/2,hh))
    return o
if __name__=='__main__':
    x0,y0,x1,y1=map(float,sys.argv[2:6]); lo,hi=(map(float,sys.argv[6:8]) if len(sys.argv)>7 else (2.9,5.2)); st=.25; nx,ny=int((x1-x0)/st),int((y1-y0)/st)
    X,Y=np.meshgrid(x0+(np.arange(nx)+.5)*st,y0+(np.arange(ny)+.5)*st); Z=p.G[p.KT.query(np.stack([X.ravel(),Y.ravel()],1),k=1)[1],2].reshape(X.shape); Z=nd.median_filter(Z,9); V=np.zeros_like(X); C=np.zeros_like(X); HH=np.zeros_like(X); SS=[]
    for s in sorted(map(int,p.P)):
        if s<270: continue
        cam=p.P[str(s)]
        if not(x0-45<cam[0]<x1+45 and y0-45<cam[1]<y1+45): continue
        fr=np.zeros_like(X); 
        for u,w,h in blobs(s):
            q,d=p.ray(s,u,w); e=d[:2]/np.hypot(*d[:2]); dx,dy=X-q[0],Y-q[1]; t=dx*e[0]+dy*e[1]; l=np.abs(dx*e[1]-dy*e[0]); H=q[2]+t*d[2]/np.hypot(*d[:2])-Z; sg=.35+.015*t; a=np.exp(-(l/sg)**2/2)*(t>2)*(t<48)*np.exp(-(np.maximum(0,np.maximum(lo-H,H-hi))/.5)**2)/(1+t/25); m=a>fr; fr[m]=a[m]; HH+=a*H; C+=a
        V+=fr
    M=nd.maximum_filter(V,9); pk=[(V[j,i],X[j,i],Y[j,i],HH[j,i]/max(C[j,i],1e-6)) for j,i in zip(*np.where((V==M)&(V>1.0)))]; pk.sort(reverse=True)
    for k in pk[:60]: print('%.2f  %.1f %.1f  h %.1f'%k)
    v=cv2.applyColorMap((np.clip(V/V.max()*1.3,0,1)*255).astype(np.uint8)[::-1],cv2.COLORMAP_INFERNO); v=cv2.resize(v,None,fx=4,fy=4)
    for l in open('dump0.txt'):
        d=l.split()
        if 'lamp' in d[0] and 'nyc' not in d[0]:
            x,y=float(d[1]),float(d[2])
            if x0<x<x1 and y0<y<y1: cv2.circle(v,(int((x-x0)*16),int((y1-y)*16)),7,(255,255,0),1)
    cv2.imwrite(sys.argv[1],v)
