import zipfile,os,io,sys,json
from PIL import Image,ImageOps,ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad/ownphotos/'
z=zipfile.ZipFile('/mnt/user-data/uploads/3900b692-1692-4194-9819-d880b3418dce/Photos-1-001.zip'); R=[]
for i in z.infolist():
    n=os.path.basename(i.filename).replace('~','_'); open(S+'img/'+n,'wb').write(z.read(i))
    im=Image.open(S+'img/'+n); e=im.getexif(); x=e.get_ifd(0x8769); g=e.get_ifd(0x8825)
    t=x.get(0x9003) or e.get(306) or n; f=x.get(0xA405) or x.get(0x920A); R.append((str(t),n,im.size,str(f),bool(g and 2 in g),x.get(0x829A),x.get(0x8827),x.get(0x829D)))
R.sort(); json.dump([list(map(str,r)) for r in R],open(S+'list.json','w'))
W,H,C=400,330,6; per=24
for s in range(0,len(R),per):
    q=R[s:s+per]; sh=Image.new('RGB',(W*C,H*((len(q)+C-1)//C)),(20,20,20)); d=ImageDraw.Draw(sh)
    for k,r in enumerate(q):
        im=ImageOps.exif_transpose(Image.open(S+'img/'+r[1])).convert('RGB'); im.thumbnail((W-6,H-26)); x,y=k%C*W,k//C*H; sh.paste(im,(x+3,y+22)); d.text((x+4,y+5),'%02d  %s'%(s+k,r[0][:16]),fill=(255,255,0))
    sh.save(S+'sheet%d.jpg'%(s//per),quality=88)
for k,r in enumerate(R): print('%02d'%k,*r[:5])
