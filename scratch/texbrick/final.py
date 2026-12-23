import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/948675706019/scratchpad/texbrick/'; fnt=ImageFont.load_default(24); W,H=960,540
V=[('tour_0900',(2580,1100,840),'g6','t6'),('tour_0892',(0,1100,1100),'g6','t6'),('tour_1058',(1180,1120,700),'g6','t6'),('kid_1060',(300,400,800),'g6s','t6s'),('drone2_0332',(200,350,640),'g6','t6'),('tour_0334',(2900,850,900),'g6','t6'),('tour_0216',(2900,850,900),'g6','t6'),('tour_0502',(300,1000,900),'g6','t6'),('tour_0916',(3080,1080,760),'g6','t6'),('tour_0648',(2100,1150,900),'g6','t6')]
def cap(i,t):
    i=Image.fromarray(i[...,::-1]); d=ImageDraw.Draw(i); d.rectangle((0,0,16+d.textlength(t,fnt),36),fill=(0,0,0)); d.text((8,4),t,font=fnt,fill=(255,255,255)); return np.array(i)[...,::-1]
for n,(x,y,w),b,a in V:
    I=[cv2.imread(f'{S}{a}/{n}_film.jpg'),cv2.imread(f'{S}{b}/{n}.jpg'),cv2.imread(f'{S}{a}/{n}.jpg')]; h=w*9//16; f,s=n.split('_'); q='%s %d:%02d'%(f,int(s)//60,int(s)%60); y=min(y,2160-h); x=min(x,3840-w)
    r=[np.hstack([cap(cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA),t) for i,t in zip(I,('film '+q,'before (main)','after'))]),np.hstack([cv2.resize(i[y:y+h,x:x+w],(W,H),interpolation=cv2.INTER_CUBIC) for i in I])]; cv2.imwrite(f'{S}final_{n}.jpg',np.vstack(r),[1,90])
