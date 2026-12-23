import cv2,numpy as np,sys
def bands(i,mm):
    l=np.log((cv2.cvtColor(i,cv2.COLOR_BGR2GRAY)/255.)**2.2+2e-3).astype(np.float32); g=lambda s:cv2.GaussianBlur(l,(0,0),s/mm); L=[g(4),g(10),g(25),g(60),g(150)]; return [round(float((L[k]-L[k+1]).std()),3) for k in range(4)]
B=dict(hexA=(0,0,890,420,2.667),blkA=(0,0,890,600,2.667),blkB=(0,0,890,640,3.33),panA=(520,360,370,230,2.667),panB=(480,400,380,220,2.667),setA=(0,0,890,640,2.667),setB=(0,0,890,640,3.33),aspA=(420,400,440,230,4.44),aspB=(0,0,760,640,2.667),aspC=(0,0,470,640,2.667))
for n in sys.argv[2:] or B:
    x,y,w,h,mm=B[n]; i=cv2.imread(f'{sys.argv[1]}/{n}.jpg')
    if i is None: continue
    a,b=i[y:y+h,x:x+w],i[y:y+h,908+x:908+x+w]; f=lambda c:(np.median(c.reshape(-1,3),0)[::-1]).astype(int)
    A,Bb=f(a),f(b); print(n,'film',A,'ours',Bb,'film/ours lin',np.round((A/Bb)**2.2,2),'| contrast 1-2 3-5 7-12 18-30 cm film',bands(a,mm),'ours',bands(b,mm))
