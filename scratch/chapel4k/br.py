"""br.py PAIR name fx0 fy0 fx1 fy1 ox0 oy0 ox1 oy1 ... : linear means of the darkest half and brightest tenth, film and ours (1817 px coordinates, ours in the lower half)"""
import sys,cv2,numpy as np
p=cv2.imread(sys.argv[1])[...,::-1].astype(float)/255; k=p.shape[1]/1817; lin=np.where(p<=.04045,p/12.92,((p+.055)/1.055)**2.4); L=np.array([.2126,.7152,.0722])
def st(b):
    x0,y0,x1,y1=[int(v*k) for v in b]; a=lin[y0:y1,x0:x1].reshape(-1,3); l=a@L; o=np.argsort(l); n=len(o); f=lambda i,j: a[o[int(n*i):int(n*j)]].mean(0); return a.mean(0),f(.05,.5),f(.9,1)
a=sys.argv[2:]
for i in range(0,len(a),9):
    F=st(list(map(float,a[i+1:i+5]))); O=st(list(map(float,a[i+5:i+9]))); fm=lambda v:' '.join('%.3f'%x for x in v)
    print(a[i].ljust(12),*[f"{n} film {fm(f)} ours {fm(o)} x[{fm(f/o)}]" for n,f,o in zip(('mean','dark','top10'),F,O)],sep='\n   ')
