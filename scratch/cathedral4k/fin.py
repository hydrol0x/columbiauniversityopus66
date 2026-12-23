import sys
from PIL import Image, ImageDraw, ImageFont
C='/tmp/claude-0/s/948675706019/scratchpad/cathedral4k/'; H=900
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
J=[('west','A',C+'ph/01101v.jpg',None,None,'photo: Library of Congress 01101, 2018'),
   ('portal','B',C+'ph/c109.jpg',None,(0,1333,1500,2458),'photo: Wikimedia Commons, May 2026'),
   ('close','C',C+'ph/3c18684.jpg',None,(0,333,1600,1600),'photo: Library of Congress 3c18684, about 1917'),
   ('flank','S',C+'m/side.jpg',(2400,0,3600,900),None,'photo: Wikimedia Commons, about 2006-2010')]
for n,k,p,pc,oc,cap in J:
    a=Image.open(p).convert('RGB'); a=a.crop(pc) if pc else a
    im=[a]+[Image.open(C+d+k+'.jpg').convert('RGB') for d in ('fin_before/','fin_after/')]
    if oc: im=[im[0]]+[i.crop(oc) for i in im[1:]]
    im=[i.resize((round(i.width*H/i.height),H),Image.LANCZOS) for i in im]
    o=Image.new('RGB',(sum(i.width for i in im)+20,H+36),(255,255,255)); d=ImageDraw.Draw(o); x=0
    for i,t in zip(im,(cap,'before','after')): o.paste(i,(x,36)); d.text((x+6,5),t,fill=(0,0,0),font=F); x+=i.width+10
    o.save(C+'final_'+n+'.jpg',quality=88); print(n,o.size)
