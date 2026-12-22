import sys; from PIL import Image; import numpy as np
A=Image.open(sys.argv[1]).convert('RGB'); a=np.asarray(A).astype(float)
def L(c): c=c/255; return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def S(v): return (np.where(v<.0031308,v*12.92,1.055*np.maximum(v,1e-6)**(1/2.4)-.055)*255).round()
def c(n,row,f,m):
    y=540*row; F=L(a[y+f[1]:y+f[3],f[0]:f[2]].reshape(-1,3)).mean(0); M=L(a[y+m[1]:y+m[3],960+m[0]:960+m[2]].reshape(-1,3)).mean(0); print('%-16s film %s mine %s ratio %s'%(n,S(F),S(M),(F/M).round(2)))
exec(open(sys.argv[2]).read())
