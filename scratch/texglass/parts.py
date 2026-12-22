import sys; from cmp import *
rows=[]
for n in sys.argv[2:]:
    f=load(n); sk=[l.split()[1] for F in('A','B') for l in open(T+F+'.txt') if l.split() and l.split()[0]==n][0]; a=[shade(f,sk,w) for w in((1,0,0),(0,1,0),(0,0,1),(1,1,1))]; g=np.isin(f.mat,list(MATS))
    print(n,'HDR on panes: base',np.median(f.hdr[g],0).round(3),' emit',np.median(f.emit[g],0).round(3),' mirror',np.median(f.mir[g],0).round(3),' expo',f.post[5],'INTERIOR',f.d['ubo'].ravel()[240:244],'misc',f.d['ubo'].ravel()[236:240]); fm=cv2.resize(film(n),(f.w,f.h)); rows.append(np.hstack([fm]+a))
cv2.imwrite(sys.argv[1],np.vstack(rows))
