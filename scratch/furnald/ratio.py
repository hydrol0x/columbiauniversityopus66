# ratio.py DIR : region colours (linear) relative to the wall region, video against render
import cv2,sys,numpy as np
from und import und
R={1914:{'wall':((200,170,220,205),(200,170,220,205)),'steps':((240,300,290,340),(240,300,270,340)),'landing':((400,335,440,358),(400,335,440,358)),'brick':((40,290,120,330),(40,290,120,330)),'redbrick':((190,95,230,100),(190,95,230,100)),'pier':((354,235,370,250),None),'path':((470,290,600,320),(480,290,600,320))},
 1934:{'wall':((480,170,505,200),(480,170,505,200)),'steps':((235,277,262,290),(225,278,262,290)),'court':((250,320,330,350),(250,320,330,350)),'lawn':((20,290,120,330),(20,300,120,340)),'hedge':((380,278,520,290),(380,285,520,300)),'bench':((500,312,590,320),(500,312,590,320)),'cornice':((450,95,500,105),(450,105,500,115)),'pavwall':((330,190,345,240),(330,190,340,240))},
 2014:{'wall':((60,215,90,222),(60,215,90,222)),'lawn':((300,285,420,300),(300,285,420,300)),'ivy':((220,325,380,350),(220,335,380,355)),'court':((90,300,150,305),(100,300,130,305)),'path':((500,300,540,320),(520,310,600,330)),'bark':((180,180,200,260),(180,180,200,260))}}
lin=lambda c:(np.asarray(c,float)/255)**2.2
d=sys.argv[1]
for s,q in R.items():
    und(s,0,0,640,360,1,0,'u/_r.jpg'); a=cv2.imread('u/_r.jpg').astype(float); a=np.clip((a-8)/1.25,0,255); b=cv2.imread(f'{d}/f{s}.jpg').astype(float)
    g=lambda im,r: lin(im[r[1]:r[3],r[0]:r[2]]).reshape(-1,3).mean(0)[::-1]
    w=[g(a,q['wall'][0]),g(b,q['wall'][1])]; print(s,'wall video',np.round((w[0])**(1/2.2)*255),'render',np.round(w[1]**(1/2.2)*255),'gain',np.round(w[0]/w[1],2))
    for k,r in q.items():
        if k=='wall' or r[1] is None: continue
        v=g(a,r[0]); x=g(b,r[1]); print('   %-9s video/wall %s render/wall %s  need x%s'%(k,np.round(v/w[0],2),np.round(x/w[1],2),np.round((v/w[0])/(x/w[1]),2)))
