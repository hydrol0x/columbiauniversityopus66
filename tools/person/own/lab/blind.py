# material for the blind test: one rendering and six pictures each, the five wrong ones the likest by SFace (hard) ; key apart
from same import *
O=L+'out/blind/'; os.makedirs(O,exist_ok=True); r=np.random.default_rng(20261226); T=sorted(glob.glob(L+'../test/t*.jpg')); names=[os.path.basename(t)[:3] for t in T]; P=np.array([feat(cv2.imread(t)) for t in T]); key=[]; order=r.permutation(len(names))
def sq(a,n): h,w=a.shape[:2]; k=n/max(h,w); a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); o=np.full((n,n,3),200,np.uint8); y,x=(n-a.shape[0])//2,(n-a.shape[1])//2; o[y:y+a.shape[0],x:x+a.shape[1]]=a; return o
for q,i in enumerate(order):
    s=P@P[i]; s[i]=-9; wrong=np.argsort(-s)[:5]; six=r.permutation(np.r_[i,wrong]); f=int(r.choice([1,2,3])); a=sq(cv2.imread(L+'out/t/%s_f%d.png'%(names[i],f)),720); g=[]
    for k,j in enumerate(six): b=sq(cv2.imread(T[j]),360); cv2.putText(b,str(k+1),(10,40),0,1.3,(255,255,255),6); cv2.putText(b,str(k+1),(10,40),0,1.3,(0,0,0),2); g.append(b)
    cv2.imwrite(O+'q%02d.jpg'%(q+1),np.hstack([a,np.vstack([np.hstack(g[:3]),np.hstack(g[3:])])]),[cv2.IMWRITE_JPEG_QUALITY,90]); key.append('q%02d %d  (%s, view %d)'%(q+1,int(np.nonzero(six==i)[0][0])+1,names[i],f))
open(L+'out/blind_KEY.txt','w').write('\n'.join(key)+'\n'); print(len(key),'questions')
