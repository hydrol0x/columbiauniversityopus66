import cv2,numpy as np,glob,os,sys
F=sys.argv[1] if len(sys.argv)>1 else '/tmp/claude-0/s/948675706019/scratchpad/full/'; A=[];B=[];SA=[];SB=[]
for f in sorted(glob.glob(F+'[0-9]*.png')):
    s=int(os.path.basename(f)[:-4]); i=cv2.imread(f); n=np.load(f[:-4]+'.npz'); z=n['z']/50.; u,r=i[:,:640],i[:,640:]; m=(z>0)&(z<200)&(u.max(-1)>3)
    if s>1000: continue
    p=[2,5,10,25,50,75,90,95,98]; g=lambda x:cv2.cvtColor(cv2.GaussianBlur(x,(0,0),1.5),cv2.COLOR_BGR2GRAY); A.append(np.percentile(g(u)[m],p)); B.append(np.percentile(g(r)[m],p))
    hs=lambda x:cv2.cvtColor(cv2.GaussianBlur(x,(0,0),2),cv2.COLOR_BGR2LAB).astype(float); la,lb=hs(u)[m],hs(r)[m]; SA.append(np.hypot(la[:,1]-128,la[:,2]-128).mean()); SB.append(np.hypot(lb[:,1]-128,lb[:,2]-128).mean())
print('percentiles',p); print('film',np.mean(A,0).round()); print('ours',np.mean(B,0).round()); print('chroma film %.1f ours %.1f'%(np.mean(SA),np.mean(SB)),len(A))
