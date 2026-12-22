# contrast of flat pale stone, film against ours, in windows where our render shows bare wall. flat.py FULLDIR MAT [SEC,..]
import sys,glob,cv2,numpy as np,os
F=sys.argv[1]; M=int(sys.argv[2]); only=sys.argv[3].split(',') if len(sys.argv)>3 else None; R=[]
B=(.7,1.4,2.8,5.6)
def band(l): return [cv2.GaussianBlur(l,(0,0),a)-cv2.GaussianBlur(l,(0,0),2*a) for a in B]
for f in sorted(glob.glob(F+'*.npz')):
    s=os.path.basename(f)[:4]
    if only and str(int(s)) not in only: continue
    n=np.load(f); d=n['id']; d=(d[...,0] if d.ndim==3 else d).astype(int)-1; ok=(d==M).astype('f4')
    if ok.mean()<.02: continue
    i=cv2.imread(f[:-4]+'.png'); 
    if i is None: continue
    ok=cv2.erode(ok,np.ones((5,5))); lin=lambda x:np.log((x/255.).astype('f4')[...,1]**2.2+.004); a,b=lin(i[:,:640]),lin(i[:,640:]); fa,fb=band(a),band(b); z=n['z']/50.
    for y in range(0,360-40,20):
        for x in range(0,640-56,28):
            w=(slice(y,y+40),slice(x,x+56))
            if ok[w].min()<1 or not (0<z[w].min() and z[w].max()<40): continue
            ca=[float(q[w].std()) for q in fa]; cb=[float(q[w].std()) for q in fb]
            if max(cb)>.06: continue
            R.append((int(s),x,y,float(np.median(z[w])),*ca,*cb))
R=np.array(R); print(len(R),'windows',len(set(R[:,0])),'frames'); 
for lo,hi in ((0,8),(8,16),(16,40)):
    q=R[(R[:,3]>=lo)&(R[:,3]<hi)]
    if len(q)<6: continue
    print(f'{lo}-{hi} m n={len(q)}','film q25',np.percentile(q[:,4:8],25,axis=0).round(4),'median',np.median(q[:,4:8],0).round(4),'| ours median',np.median(q[:,8:12],0).round(4))
np.save('flat.npy',R); c=sorted(set(R[:,0].astype(int))); print(c)
