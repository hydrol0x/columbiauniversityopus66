from cam import *
c,rs=json.load(open('c526.json')); a=cv2.imread('sr526.png'); ppm=20; Y0,Y1,Z0,Z1=139.4,173.1,58,101
o=orthors(a,c,rs,planeX(-97.2,Y0,Y1,Z0,Z1,ppm),4); L=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype(float)
B=[60.1,62.95,65.8,68.75,71.6,74.45,77.3,80.15,83.0,85.85,88.7,91.5,94.3,97.0]; W=(Y1-Y0)/21
for r in range(13,-1,-1):
    s=''
    for k in range(21):
        x0=int((k+.28)*W*ppm); x1=int((k+.72)*W*ppm); zs=np.arange(B[r]-.1,B[r]+2.55,.12); p=np.array([L[int((Z1-z)*ppm),x0:x1].mean() if 0<=int((Z1-z)*ppm)<L.shape[0] else 0 for z in zs])
        hi=np.percentile(p,88); lo=p.min(); 
        # reference: brightness of the shades in this storey (upper quartile over neighbours)
        n0=max(0,k-4);n1=min(21,k+5); ref=np.percentile([L[int((Z1-z)*ppm),int((q+.3)*W*ppm):int((q+.7)*W*ppm)].mean() for q in range(n0,n1) for z in zs[::3]],80)
        dark=p<ref*.90; h=0; seen=False; miss=0
        for z,d in zip(zs,dark):
            if d: h=z-B[r]+.12; seen=True; miss=0
            elif seen:
                miss+=1
                if miss>1: break
            elif z-B[r]>.7: break
        s+='%d'%min(9,max(0,round(h/2.6*10)))
    print('%.1f'%B[r],s)
