# sky.py DIR: colour of the sky in film and in ours, tour, as displayed; clipped blocks left out
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
d=sys.argv[1]; R=[]; 
for f in sorted(glob.glob(d+'/tour*.npz')):
    q=np.load(f)
    A,B=q['us'],q['rs']
    if len(A)<100 or A.shape!=B.shape: continue
    a=np.median(A[A.max(1)<235],0)[::-1] if (A.max(1)<235).sum()>60 else [np.nan]*3; b=np.median(B[B.max(1)<235],0)[::-1] if (B.max(1)<235).sum()>60 else [np.nan]*3; R.append((int(q['sec']),len(A),(A.max(1)>=235).mean(),(B.max(1)>=235).mean(),*a,*b))
R=np.array(R); lin=lambda c:np.where(c/255<=.04045,c/255/12.92,((c/255+.055)/1.055)**2.4)
for a,b in ((0,300),(300,700),(700,1020),(1020,1300),(1300,1600),(1600,1900),(1900,2400)):
    k=(R[:,0]>=a)&(R[:,0]<b); 
    if k.sum()<2: continue
    m=np.nanmedian(R[k,4:],0); f,o=lch(lin(m[:3])),lch(lin(m[3:])); F1,O1=lch(lin(R[k,4:7])),lch(lin(R[k,7:10])); print('%4d-%4d %3d frames clipped film %.2f ours %.2f  film %s ours %s  film L %.2f C %.3f h %3.0f  ours L %.2f C %.3f h %3.0f'%(a,b,k.sum(),R[k,2].mean(),R[k,3].mean(),m[:3].round(),m[3:].round(),*f,*o))
