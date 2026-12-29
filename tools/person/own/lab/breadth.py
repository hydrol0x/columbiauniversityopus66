#!/usr/bin/env python3
# breadth.py [--sheet OUT.jpg] DIR...: how broad the skin is that one sees, by the edge of the face in the segmenter's mask, at five heights, in shares of eyes to chin edge: drawn heads against their photographs, in per cent.
# In each DIR: NAME_0.png the photograph as the door shows it, NAME_1.png the drawn head from the same side (the door's two views, cut out; NAME_3.png tells which names there are). MediaPipe's points only say where eyes, nose and mouth are, for of a difference in breadth they report two thirds.
# 28 December 2026, photograph's own camera, eyes: 01 03 14 19 20 22 23 31 37 40 47 48 50 of numbers.txt and SFHQ sample_2x4 column 1 row 0; median +11 %.
import sys,glob,cv2,numpy as np,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]; import see
LV={'eyes':None,'nose foot':2,'mouth':13,'under lip':17,'chin':200}
def m(im,draw=None):
    im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); q=see.points(im[...,::-1].copy())
    if q is None: return None
    p=q[0][:,:2]; mk=see.masks(im[...,::-1].copy())[0]; f=mk[...,3].astype('f4'); u=p[263]-p[33]; a=np.arctan2(u[1],u[0]); R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]); c=p[1]; Q=(p-c)@R.T; e=np.linalg.norm(u); eyeY=(Q[33,1]+Q[263,1])/2; o=[]
    for k,l in LV.items():
        y=eyeY if l is None else Q[l,1]; r=np.arange(-1.7,1.7,.004)*e; P=np.c_[r,np.full(len(r),y)]@R+c; v=cv2.remap(f,(P[:,0]*f.shape[1]/im.shape[1]).astype('f4').reshape(1,-1),(P[:,1]*f.shape[0]/im.shape[0]).astype('f4').reshape(1,-1),1)[0]>.5; i=j=len(r)//2
        while j<len(r)-1 and v[j]: j+=1
        while i>0 and v[i]: i-=1
        o.append((r[j]-r[i])); 
        if draw is not None: cv2.line(draw,tuple(int(t/2) for t in P[i]),tuple(int(t/2) for t in P[j]),(0,255,0),1)
    # chin's edge straight down
    r=np.arange(0,2.2,.004)*e; P=np.c_[np.zeros(len(r)),r]@R+c; v=cv2.remap(f,(P[:,0]*f.shape[1]/im.shape[1]).astype('f4').reshape(1,-1),(P[:,1]*f.shape[0]/im.shape[0]).astype('f4').reshape(1,-1),1)[0]; b=cv2.remap(mk[...,2].astype('f4'),(P[:,0]*f.shape[1]/im.shape[1]).astype('f4').reshape(1,-1),(P[:,1]*f.shape[0]/im.shape[0]).astype('f4').reshape(1,-1),1)[0]; j=int(np.argmax((v<.5)&(r>Q[17,1]))); chin=r[j]
    if draw is not None: cv2.circle(draw,tuple(int(t/2) for t in P[j]),3,(0,0,255),-1)
    return np.r_[o,e,chin-eyeY,Q[152,1]-eyeY,Q[13,1]-eyeY]
if __name__=='__main__':
    A_=sys.argv[1:]; OUT=A_[1] if A_[:1]==['--sheet'] else None; dirs=A_[2:] if OUT else A_; T={}; S=[]
    for f in sorted(glob.glob(dirs[-1]+'/*_3.png')):
        n=os.path.basename(f)[:-6]; row=[]; ims=[]
        for g in [dirs[-1]+'/%s_0.png'%n]+[d+'/%s_1.png'%n for d in dirs]:
            i=cv2.imread(g); z=i.copy(); row.append(m(i,z)); ims.append(z)
        if any(r is None for r in row): continue
        T[n]=np.array(row); S.append(np.hstack(ims))
    N=list(T); A=np.array([T[n] for n in N]); H=A[:,:,6:7]; 
    print('breadth by the edge of the skin against eyes to chin edge, % more than the photograph; then the distance of the eyes likewise'); print(' '*8+''.join('%22s'%d for d in dirs))
    r=A[:,:,:5]/H; x=(r[:,1:]/r[:,:1]-1)*100; ed=(A[:,1:,5]/H[:,1:,0])/(A[:,:1,5]/H[:,:1,0])*100-100
    for i,n in enumerate(N): print('%-7s'%n+' | '.join(' '.join('%+5.0f'%v for v in x[i,k])+'  eyes %+3.0f'%ed[i,k] for k in range(len(dirs))))
    print('median '+' | '.join(' '.join('%+5.1f'%v for v in np.median(x[:,k],0))+'  eyes %+3.1f'%np.median(ed[:,k]) for k in range(len(dirs))))
    if OUT: cv2.imwrite(OUT,np.vstack([np.hstack(S[i:i+2]) for i in range(0,len(S)//2*2,2)][:4]))
