import cv2,numpy as np
def lin(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
LUM=np.array([.3,.59,.11])
def bands(rgb,mm,S=(1.2,2.4,4.8,9.6,19)):
    l=np.log(lin(rgb.astype(np.float64)/255)@LUM+.01); out=[]
    for s in S:
        k=s/mm; d=cv2.GaussianBlur(l,(0,0),k)-cv2.GaussianBlur(l,(0,0),k*1.6); m=int(k*3)+2; out.append(d[m:-m,m:-m].std())
    return np.array(out)
def hist(rgb,mm,s=1.2):
    l=np.log(lin(rgb.astype(np.float64)/255)@LUM+.01); l=cv2.GaussianBlur(l,(0,0),max(.3,s/mm*.5)); l=l-np.median(l); return np.percentile(l,(.5,1,2,5,10,25,75,90,95,99)).round(3)
if __name__=='__main__':
    i=cv2.imread('ph/12463u.tif')[...,::-1]
    for n,(y0,y1,x0,x1) in dict(mid=(3525,3930,800,1700),left=(3525,4200,345,720),right=(3600,4200,2700,3000)).items():
        a=i[y0:y1,x0:x1]; print(n,a.reshape(-1,3).mean(0).round(),bands(a,1.1).round(3),hist(a,1.1))
