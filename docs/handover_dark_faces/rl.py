import sys,glob,os,numpy as np
def load(d,n):
    v=np.fromfile(f'{d}/{n}.lin','f4'); m=np.fromfile(f'{d}/{n}.msr','i4',2); w,h=m; return v[0],v[1:].reshape(h,w,12)
Y=np.array([.2126,.7152,.0722]); 
if __name__=='__main__':
  for d in sys.argv[1:]:
    print(d,' lum of cloth | floor | per colour (light arriving) cloth floor | ratio | colour cloth | ao cloth scr/baked')
    for f in sorted(glob.glob(d+'/*.lin'),key=os.path.getmtime):
        n=os.path.basename(f)[:-4]; ex,a=load(d,n); h,w,_=a.shape; who=np.where((a[...,10]<0)&(a[...,9]>50),np.round(a[...,9]-.0),0)
        L=a[...,:3]@Y; C=np.maximum(a[...,3:6]@Y,1e-4)
        ys,xs=np.nonzero(who==105)
        if len(ys)==0: print(n,'nobody',np.unique(who)); continue
        y0,y1=ys.min(),ys.max(); H=y1-y0; jk=(who==105)&(np.arange(h)[:,None]>y0+.50*H)&(np.arange(h)[:,None]<y0+.80*H)
        fl=np.zeros((h,w),bool); x0,x1=xs.min(),xs.max(); fy=slice(max(0,y0-2),y0+int(.12*H)); fl[fy,max(0,x0-40):max(0,x0-6)]=1; fl[fy,x1+6:x1+40]=1; fl&=(who==0)
        e=L/C
        print(f'{n:4s} {np.median(L[jk]):.5f} {np.median(L[fl]):.5f} | {np.median(e[jk]):.4f} {np.median(e[fl]):.4f} | {np.median(e[jk])/np.median(e[fl]):.3f} | {np.median(C[jk]):.3f} {np.median(C[fl]):.3f} | {np.median(a[...,11][jk]):.2f} {np.median(a[...,6][jk]):.2f} | n {jk.sum()} {fl.sum()}')
