import sys; from PIL import Image; import numpy as np
im=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float); s=1.2422
lin=lambda c: np.where(c<=10.3,c/255/12.92,((c/255+.055)/1.055)**2.4)
R={'red R':(1055,300,1095,500),'red mid':(300,330,560,345),'pale top':(985,85,1010,110),'low pale':(560,625,580,650),'low pale2':(700,680,725,700),'head pale':(1040,695,1165,712),'panel red':(840,720,870,800),'turret':(930,600,985,800),'sky':(1150,100,1250,200)}
O={'red R':(2350,300,2390,500),'red mid':(1600,330,1860,345),'pale top':(2238,45,2275,60),'low pale':(1845,615,1865,640),'low pale2':(1935,680,1955,690),'head pale':(2330,695,2460,712),'panel red':(2105,710,2150,800),'turret':(2205,600,2270,800),'sky':(2420,100,2530,200)}
for k in R:
    f=lambda b: np.median(im[int(b[1]*s):int(b[3]*s),int(b[0]*s):int(b[2]*s)].reshape(-1,3),0)
    a,b=f(R[k]),f(O[k]); print(f'{k:10s} film',a.astype(int),'ours',b.astype(int),'ratio lin',np.round(lin(a)/lin(b),2))
