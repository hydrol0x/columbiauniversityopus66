"""mo.py CROP.jpg fx0 fy0 fx1 fy1 ox0 oy0 ox1 oy1 : film and ours (both in picture pixels of a crop made by cf.py) as brick and mortar, ours blurred until its fine detail is as soft as the film's"""
import sys,cv2,numpy as np
i=cv2.imread(sys.argv[1])[...,::-1].astype(np.float32)/255; lin=np.where(i<=.04045,i/12.92,((i+.055)/1.055)**2.4).astype(np.float32); L=np.array([.2126,.7152,.0722],np.float32)
b=list(map(int,sys.argv[2:10])); F=lin[b[1]:b[3],b[0]:b[2]]; O=lin[b[5]:b[7],b[4]:b[6]]
def sharp(a): l=a@L; l=l/l.mean(); g=l-cv2.GaussianBlur(l,(0,0),1.5); return g.std()/ (l-cv2.GaussianBlur(l,(0,0),12)).std()
best=min(np.arange(0,5,.25),key=lambda s:abs(sharp(cv2.GaussianBlur(O,(0,0),s) if s else O)-sharp(F))); O2=cv2.GaussianBlur(O,(0,0),float(best)) if best else O
def parts(a):
    l=a@L; m=cv2.GaussianBlur(l,(0,0),14); r=l/m; q=np.quantile(r,[.12,.5,.90,.99]); a=a.reshape(-1,3); r=r.ravel(); return a[(r>q[0])&(r<q[1])].mean(0),a[(r>q[2])&(r<q[3])].mean(0),a.mean(0),l.std()/l.mean()
A,B,O1=parts(F),parts(O2),parts(O); s=lambda v:' '.join('%.3f'%x for x in v); print('blur',best)
for n,k in (('brick',0),('mortar',1),('mean',2)): print(n.ljust(7),'film',s(A[k]),'ours',s(B[k]),'x',s(A[k]/B[k]))
print('contrast',A[3].round(2),B[3].round(2),'unblurred',O1[3].round(2))
