import numpy as np,os,sys
O=os.environ['O']
def ours(): return np.array([list(map(int,l.split())) for l in open(O+'/hmap.txt') if l.count(' ')>1200],float)/100
def lid():
    P=np.load(O+'/pts.npy'); P=P[(P[:,4]==1)&(P[:,2]<80)]; L=np.full((300,1300),np.nan); ix=((P[:,0]+130)/.2).astype(int); iy=((P[:,1]+100)/.2).astype(int); k=(ix>=0)&(ix<1300)&(iy>=0)&(iy<300); o=np.lexsort((P[k,2],iy[k]*1300+ix[k])); q=(iy[k]*1300+ix[k])[o]; z=P[k,2][o]; u,s,n=np.unique(q,return_index=True,return_counts=True); L.flat[u]=z[s+n//2]; return L
if __name__=='__main__':
    import cv2; H,L=ours(),lid(); print(H.shape); D=H-L; ok=~np.isnan(D)
    im=np.zeros((300,1300,3),np.uint8)+60; d=np.clip(np.nan_to_num(D),-2,2)/2
    im[ok]=np.stack([np.where(d<0,255,255*(1-d)),255*(1-abs(d)),np.where(d>0,255,255*(1+d))],-1)[ok]
    im=cv2.resize(im[::-1],None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
    for x in range(-120,130,20): cv2.putText(im,str(x),(int((x+130)*10),12),0,.4,(0,0,0),1); cv2.line(im,(int((x+130)*10),0),(int((x+130)*10),4),(0,0,0),1)
    for y in range(-90,-40,10): cv2.putText(im,str(y),(2,int((-40-y)*10)+4),0,.4,(0,0,0),1)
    cv2.imwrite(O+'/hm.png',im)
