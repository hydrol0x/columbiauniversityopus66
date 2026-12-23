import cv2,numpy as np,sys
O='k4/'; lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
# col.py TAG NAME:SEC:xf,yf:xo,yo:half ...   mean linear colour of film and ours, ratio
for q in sys.argv[2:]:
    n,s,a,b,h=q.split(':'); h=int(h); r=[]
    for t,p in (('film',a),(sys.argv[1],b)):
        x,y=map(int,p.split(',')); im=cv2.imread(O+f'tour_{s}_{t}.jpg')[y-h:y+h,x-h:x+h,::-1]/255.; m=lin(im).reshape(-1,3).mean(0); r.append(m)
    g=lambda m:(np.where(m<=.0031308,m*12.92,1.055*m**(1/2.4)-.055)*255).round().astype(int)
    print(n,s,'film',g(r[0]),'ours',g(r[1]),'ratio',(r[0]/r[1]).round(2))
