import bench as b,numpy as np,cv2,sys
B=(.7,1.4,2.8,5.6)
for nm,ch,mat in (('5 m',87,'M_LIMESTONE'),('12 m',87,'M_LIMESTONE'),('5 m terracotta',40,'M_TERRACOTTA')):
    D=12 if nm[0]=='1' else 5; Q=b.wall(mat,ch=ch,h=12,w=40)
    for rev in (b.OLD,None):
        c=b.shade(rev,Q,(0,-D,3.),90,6,w=640,h=360,ss=2); l=np.log(c[...,1]+.004); R=[]
        q=[cv2.GaussianBlur(l,(0,0),a)-cv2.GaussianBlur(l,(0,0),2*a) for a in B]
        for y in range(20,300,20):
            for x in range(20,560,28): R.append([float(t[y:y+40,x:x+56].std()) for t in q])
        print(nm,'old' if rev else 'new','q25',np.percentile(R,25,axis=0).round(4),'median',np.median(R,0).round(4))
