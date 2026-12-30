import sys; sys.path.insert(0,__file__.rsplit('/',1)[0] if '/' in __file__ else '.')
import numpy as np
from PIL import Image
from rl import load,Y
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
T={'brown':(150,106,82),'dark':(112,76,58),'vdark':(78,54,43),'light':(214,170,148)}
def one(h,p='',d='live'):
    ex,a=load(d,f'S0{p}_{h}'); b=load(d,f'S1{p}_{h}')[1]; c=load(d,f'S3{p}_{h}')[1]; a,b,c=[q[::-1] for q in(a,b,c)]
    P=lin(np.asarray(Image.open(f'{d}/S0{p}_{h}.png').convert('RGB'))/255.); P3=lin(np.asarray(Image.open(f'{d}/S3{p}_{h}.png').convert('RGB'))/255.)
    H,W,_=P.shape; hh,w,_=a.shape; assert (hh,w)==(H,W),(hh,w,H,W)
    who=(a[...,10]<0)&(abs(a[...,9]-101)<.45)&(a[...,9]>50); alb=a[...,3:6]; t=lin(np.array(T[h])/255.)
    yy=np.arange(H)[:,None]*np.ones(W); ys=yy[who]; m=who&(yy>265)&(yy<520)&(alb@Y>.4*np.median(alb[who]@Y))   # face without the shorn scalp
    e=(c[...,:3]@Y)/(alb@Y+1e-6); hi=np.percentile(e[m],90); lit=m&(e>.55*hi); sh=m&(e<.22*hi)
    out=[]
    for n,k in(('sun',lit),('shade',sh)):
        if k.sum()<200: continue
        D=c[...,:3][k]; E=(a-b)[...,:3][k]; S=(b-c)[...,:3][k]; A=a[...,:3][k]; q=lambda v:v.mean(0)@Y
        pic=P[k]; top=np.percentile(pic@Y,95); med=np.median(pic,0); s=lambda v:np.round(255*np.where(v<.0031308,v*12.92,1.055*v**(1/2.4)-.055)).astype(int)
        print(f'{h:6s}{n:6s} n{k.sum():6d} albedo {np.round(np.median(alb[k],0),3)} | light: diffuse {q(D):.3f} sky sheen {q(E)/q(A)*100:.0f}% sun sheen {q(S)/q(A)*100:.0f}% of all; b/r all {A.mean(0)[2]/A.mean(0)[0]:.2f} diffuse {D.mean(0)[2]/D.mean(0)[0]:.2f} | picture median {s(med)} = {med@Y/(t@Y):.2f} of file, without sheen {s(np.median(P3[k],0))} = {np.median(P3[k],0)@Y/(t@Y):.2f}, b/r {med[2]/med[0]:.2f} (file {t[2]/t[0]:.2f}) 95% {top/(t@Y):.2f}')
if __name__=='__main__':
    for h in('vdark','dark','brown','light'): one(h,*sys.argv[1:])
