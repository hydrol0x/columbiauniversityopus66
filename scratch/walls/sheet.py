import cv2,numpy as np,glob,sys
d=sys.argv[1];pre=sys.argv[2];L=[0,1,2,3,4,5,6,11,12,21,22,23,25];o=[]
if len(sys.argv)>3: L=[int(x) for x in sys.argv[3:]]
for i in L:
    f=glob.glob(f'{d}/{i:02d}_*_c.jpg')[0]
    c=cv2.imread(f);n=cv2.imread(f.replace('_c.jpg','_n.jpg'));h=cv2.imread(f.replace('_c.jpg','_h.jpg'))
    a=cv2.resize(c,(420,420),interpolation=cv2.INTER_AREA);s=slice(800,1220)
    t=np.concatenate([a,c[s,s],n[s,s],h[s,s]],1);cv2.putText(t,f.split('/')[-1][:-6],(5,20),0,.6,(0,255,255),2);o.append(t)
for k in range(0,len(o),4): cv2.imwrite(f'{pre}{k//4}.jpg',np.concatenate(o[k:k+4]))
