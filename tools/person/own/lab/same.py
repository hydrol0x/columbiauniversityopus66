# sameness by SFace (OpenCV zoo, Apache 2.0; only a measure): pictures against renderings
import cv2,numpy as np,glob,os,sys
L='/work/face/lab/'
D=cv2.FaceDetectorYN.create(L+'dl/sf/yunet.onnx','',(320,320),.5,.3,50); R=cv2.FaceRecognizerSF.create(L+'dl/sf/sface.onnx','')
def feat(a):
    k=640/max(a.shape[:2]); a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); a=cv2.copyMakeBorder(a,60,60,60,60,cv2.BORDER_REPLICATE); D.setInputSize(a.shape[1::-1]); _,f=D.detect(a)
    if f is None: return None
    f=f[np.argmax(f[:,2]*f[:,3])]; v=R.feature(R.alignCrop(a,f)).ravel().copy(); return v/np.linalg.norm(v)
if __name__=='__main__':
    T=sorted(glob.glob(L+'../test/t*.jpg')); names=[os.path.basename(t)[:3] for t in T]; P=[feat(cv2.imread(t)) for t in T]; P=np.array([p if p is not None else np.zeros(128) for p in P]); print('pictures without a face:',[n for n,p in zip(names,P) if not p.any()]); C=P@P.T; off=C[~np.eye(len(C),dtype=bool)]; print('different people among the pictures: mean %.2f, 95 %% below %.2f, highest %.2f'%(off.mean(),np.percentile(off,95),off.max()))
    for k,what in enumerate(('from the picture\'s place','straight in front','25 degrees left','25 degrees right')):
        S=[]; miss=[]
        for i,n in enumerate(names):
            f=L+'out/t/%s_f%d.png'%(n,k)
            if not os.path.exists(f): continue
            v=feat(cv2.imread(f))
            if v is None: miss.append(n); continue
            c=P@v; S.append((n,c[i],(c>c[i]).sum()+1,np.delete(c,i).max()))
        s=np.array([x[1] for x in S]); r=np.array([x[2] for x in S]); print('%-26s same person %.2f (lowest %.2f, median %.2f), over 0.363: %d of %d; first among 25: %d of %d; others highest mean %.2f; not found %s'%(what,s.mean(),s.min(),np.median(s),(s>.363).sum(),len(s),(r==1).sum(),len(r),np.mean([x[3] for x in S]),miss)); print('   ',' '.join('%s %.2f%s'%(x[0],x[1],'' if x[2]==1 else '(%d)'%x[2]) for x in S))
