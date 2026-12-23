from PIL import Image; import numpy as np, sys
H='/tmp/claude-0/s/948675706019/scratchpad/havemeyer/'
a=Image.open(H+'big418.jpg'); S=Image.new('RGB',(1280,1620)); S.paste(a.crop((60,20,700,560)),(0,0)); S.paste(a.crop((60,740,700,1280)),(640,0)); d=Image.open(H+'big2346.jpg'); S.paste(d.crop((200,40,840,580)),(0,540)); S.paste(d.crop((200,760,840,1300)),(640,540)); e=Image.open(H+'big476.jpg'); S.paste(e.crop((0,0,640,540)),(0,1080)); S.paste(e.crop((0,720,640,1260)),(640,1080)); S.save(H+'m16.jpg',quality=92)
a=np.asarray(S).astype(float)
def L(b,p=50): return np.percentile(a[b[1]:b[3],b[0]:b[2]].reshape(-1,3),p,axis=0).round()
print('418 quoin',L((398,200,418,340)),L((1032,200,1056,340)),'pier',L((494,300,498,360)),L((1134,240,1140,300)))
print('476 quoin',L((248,1120,285,1460)),L((925,1120,960,1460)),'surround',L((180,1230,205,1480)),L((872,1270,890,1480)))
