"""m2.py FULL.jpg  name fx0 fy0 fx1 fy1 [dx dy] ... : (4K pixels of the film; ours at the same place moved by dx dy) brick and mortar apart, ours blurred like the film"""
import sys,cv2,numpy as np
i=cv2.imread(sys.argv[1])[...,::-1].astype(np.float32)/255; lin=np.where(i<=.04045,i/12.92,((i+.055)/1.055)**2.4).astype(np.float32); L=np.array([.2126,.7152,.0722],np.float32); H=lin.shape[0]//2
def sharp(a): l=a@L; l=l/l.mean(); g=l-cv2.GaussianBlur(l,(0,0),1.); return g.std()/(l-cv2.GaussianBlur(l,(0,0),8)).std()
def parts(a):
    l=a@L; m=cv2.GaussianBlur(l,(0,0),9); r=(l/m).ravel(); q=np.quantile(r,[.12,.5,.90,.99]); c=a.reshape(-1,3); return c[(r>q[0])&(r<q[1])].mean(0),c[(r>q[2])&(r<q[3])].mean(0),c.mean(0),(l/m).std()
s=lambda v:' '.join('%.3f'%x for x in v); a=sys.argv[2:]; R=[]
for k in range(0,len(a),7):
    n=a[k]; x0,y0,x1,y1,dx,dy=map(int,a[k+1:k+7]); F=lin[y0:y1,x0:x1]; O=lin[H+y0+dy:H+y1+dy,x0+dx:x1+dx]; best=min(np.arange(0,4,.2),key=lambda s:abs(sharp(cv2.GaussianBlur(O,(0,0),float(s)) if s else O)-sharp(F))); O2=cv2.GaussianBlur(O,(0,0),float(best)) if best else O; A,B=parts(F),parts(O2)
    print(f"{n:8s} brick {s(A[0])} | {s(B[0])} x {s(A[0]/B[0])}   mortar {s(A[1])} | {s(B[1])} x {s(A[1]/B[1])}   rel {s(A[1]/A[0]/(B[1]/B[0]))}  contrast {A[3]:.2f} {B[3]:.2f} blur {best:.1f}"); R.append((A[0]/B[0],A[1]/B[1],A[1]/A[0]/(B[1]/B[0])))
print('median brick x',s(np.exp(np.median(np.log([r[0] for r in R]),0))),' mortar x',s(np.exp(np.median(np.log([r[1] for r in R]),0))),' rel',s(np.exp(np.median(np.log([r[2] for r in R]),0))))
