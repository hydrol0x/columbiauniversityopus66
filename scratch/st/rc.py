"""rc.py OUT H SHEET index:x:y:z:half[:clip] ... : cut again from the last renders of SHEET (no new render), film | ours"""
import sys; A_=sys.argv[:]; sys.argv=['x']; exec(open('pr.py').read().split("out,h=")[0]); sheet=A_[3]; h=int(A_[2]); arg=open(sheet+'.arg').read().split(); R=[]
for q in A_[4:]:
    i,x,y,z,m=q.split(':')[:5]; n,k=arg[int(i)].split(':')[:2]; x,y,z,m=map(float,(x,y,z,m)); c=AP[n+k] if n+k in AP else pose(n,k); o=cv2.imread([S+'st/r/%s_%s%s'%(sheet,i,e) for e in ('.png','.jpg','.ppm') if os.path.exists(S+'st/r/%s_%s%s'%(sheet,i,e))][0]); im=cv2.imread(S+'refvid/%s/f_%04d.jpg'%(n,int(k)//2+1)); im=und(im,c[5]) if n=='tour' else im; T=[]
    for t in (im,o):
        px,zz=v.project(np.array([[x,y,z]]),c,0.); s=t.shape[1]/640; e=m*v.focal(c[5])/zz[0]*s; cx,cy=px[0]*s; T.append(cv2.warpAffine(t,np.array([[h/2/e,0,h/2-cx*h/2/e],[0,h/2/e,h/2-cy*h/2/e]]),(h,h),flags=cv2.INTER_AREA if e*2>h else cv2.INTER_CUBIC))
    R.append(np.hstack(T))
nc=1 if len(R)<3 else 2
while len(R)%nc: R.append(R[-1]*0)
cv2.imwrite(A_[1]+'.jpg',np.vstack([np.hstack(R[i:i+nc]) for i in range(0,len(R),nc)]),[1,88])
