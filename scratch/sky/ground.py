from view import *
lin=lambda x:((x/255+.055)/1.055)**2.4
for s in [6,16,96,150,216,228,382,436,800,980,1060,1136,1168,1176,1192,1240,1306,1318,1336,1548,1580,1732,1780,1800,1862,1894,2176,2188,2198,2244,2264,2312]:
    im=cv2.imread(S+f'full/{s:04d}.png')[:,:,::-1].astype(float); z=np.load(S+f'full/{s:04d}.npz')['z']; g=z>0; f,r=im[:,:640],im[:,640:]; sk=(z==0)&(f.mean(2)>115)
    l=lambda q,m:np.exp(np.log(lin(q[m]@[.2126,.7152,.0722])+.004).mean())
    print(s,'d%.2f'%day(s),'ground film/ours %.2f'%(l(f,g)/l(r,g)),' median grey film %d ours %d'%(np.median(f[g].mean(1)),np.median(r[g].mean(1))),' sky film',f[sk].mean(0).round().astype(int).tolist(),'ours',r[sk].mean(0).round().astype(int).tolist(),'sky %.0f%%'%(sk.mean()*100))
