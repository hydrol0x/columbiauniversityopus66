from skin import *; import time
R=[]
for n in sys.argv[1].split():
    t=time.time(); s=begin(n); t1=time.time(); colour(s); t2=time.time(); print(n,len(s.im),'begin %.1f colour %.1f'%(t1-t,t2-t1),'seen tone',b8(srgb(s.tone_seen)))
    c=b8(srgb(np.exp(s.l)))
    b=quick(eyes_front2(s)) if False else quick(s.V); h=Head(b,c[...,::-1].copy(),s.nrm); b.look[1:3]*=.7
    P=[cv2.resize(s.im,(420,420),interpolation=cv2.INTER_AREA),cv2.resize((s.mask[...,[2,1,3]]*255).astype(np.uint8),(420,420)),cv2.resize(c,(420,420),interpolation=cv2.INTER_AREA)]+[b8(srgb(draw(h,*view(y,0),(420,420))[...,:3])) for y in (0,35,-70)]; R.append(np.vstack(P)); h.free(); pickle.dump(s,open(L+'w/p_%s.pkl'%n,'wb'))
cv2.imwrite(L+'v.jpg',np.hstack(R)[...,::-1])
