from rest import *; import time
R=[]
for n in sys.argv[1].split():
    f=L+'w/p_%s.pkl'%n
    if len(sys.argv)>2 or not os.path.exists(f): s=begin(n)
    else: s=pickle.load(open(f,'rb'))
    t=time.time(); colour(s,log=lambda *a:0); b=head(s); print(n,'open mm %.1f'%(s.open*1000),'gaze deg',np.degrees(s.gz[:,:2]).round(1).tolist(),'iris mm',(s.gz[:,2]*1000).round(2),'%.1f s'%(time.time()-t),'iris',[None if q is None else b8(srgb(q)).tolist() for q in iris(s)]); c=b8(srgb(np.exp(s.l))); h=Head(b,c[...,::-1].copy(),s.nrm); M,e=cam_e(s,420)
    P=[cv2.resize(s.im,(420,420),interpolation=cv2.INTER_AREA),cv2.resize(c,(420,420),interpolation=cv2.INTER_AREA)]+[b8(srgb(draw(h,*q,(420,420),light='flat' if i==0 else 'neutral')[...,:3])) for i,q in enumerate([(M,e)]+[view(y,0) for y in (0,35,-70)])]; R.append(np.vstack(P)); h.free(); pickle.dump(s,open(f,'wb'))
cv2.imwrite(L+'v.jpg',np.hstack(R)[...,::-1])
