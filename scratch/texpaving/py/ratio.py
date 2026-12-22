# colour of the brick paving over that of the stone beside it, film / ours, frame by frame
import sys,glob,os,re,numpy as np,cv2; sys.path.insert(0,sys.path[0]); from gsr import M
S='/tmp/claude-0/s/948675706019/scratchpad/'; F=os.environ.get('FULL',S+'full/'); lin=lambda c:((c/255.+.055)/1.055)**2.4; lo,hi=int(sys.argv[1]),int(sys.argv[2]); A=sys.argv[3].split(','); R=[]
sc={int(l.split()[0]):float(l.split()[2]) for l in open(F+'scores.txt')}
for f in sorted(glob.glob(F+'[0-9]*.png')):
    s=int(os.path.basename(f)[:-4])
    if not lo<=s<hi or sc.get(s,1)>.72: continue
    i=cv2.imread(f); n=np.load(f[:-4]+'.npz'); ids=(n['id'][...,0] if n['id'].ndim==3 else n['id']).astype(int)-1; z=n['z']/50.; e=cv2.dilate((cv2.morphologyEx(ids.astype(np.float32),cv2.MORPH_GRADIENT,np.ones((3,3)))>0).astype(np.uint8),np.ones((5,5)))>0; u,r=[lin(cv2.GaussianBlur(x,(0,0),1.2).astype(float))[...,::-1] for x in (i[:,:640],i[:,640:])]
    def med(ms): k=np.isin(ids,[M.index('M_'+q) for q in ms])&~e&(z<60); return (np.median(u[k],0),np.median(r[k],0)) if k.sum()>500 else None
    a=med(A); b=med(['LIMESTONE','JURA','CONCRETE'])
    if a is None: continue
    line=[s]+list(a[0]/a[1])
    if b: q=(a[0]/a[1])/(b[0]/b[1]); R.append(q); line+=list(q)
    c=lambda x:(x[0]/x[1],x[2]/x[1]); print(' '.join(f'{x:.2f}' for x in line),'| R/G B/G film %.2f %.2f ours %.2f %.2f'%(c(a[0])+c(a[1])),('stone film %.2f %.2f ours %.2f %.2f'%(c(b[0])+c(b[1]))) if b else '')
print('median over stone',np.median(R,0).round(2),len(R))
