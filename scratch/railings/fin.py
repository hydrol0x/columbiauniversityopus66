#!/usr/bin/env python3
# fin.py NAME SEC BEFORESEC U V W : final_NAME.jpg = film | before | after, run from the worktree
import sys,os,subprocess; from PIL import Image, ImageDraw
S='/tmp/claude-0/s/948675706019/scratchpad/'; R=S+'railings/'
for a in sys.argv[1:]:
    n,s,bs,U,V,W=a.split(','); U,V,W=map(int,(U,V,W)); H=W*9//16; t=R+'t_fin.jpg'
    subprocess.run([S+'slot','python3',S+'film.py','crop',t,f'tour:{s}',str(U),str(V),str(W),str(H)],env=dict(os.environ,T='1'),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,stdin=subprocess.DEVNULL)
    c=Image.open(t).convert('RGB'); hw=c.width//2; cw,ch=960,540; o=Image.new('RGB',(3*cw+16,ch+26),(20,20,20)); d=ImageDraw.Draw(o)
    b=Image.open(R+f'before/tour_{int(bs):04d}.jpg'); k=.5; h=b.height//2; b=b.crop((0,h,b.width,2*h)).crop([int(x) for x in ((U-W/2)*k,(V-H/2)*k,(U+W/2)*k,(V+H/2)*k)])
    for i,(im,l) in enumerate(((c.crop((0,0,hw,c.height)),f'film tour:{s}'),(b,f'before (tour:{bs})'),(c.crop((c.width-hw,0,c.width,c.height)),'after'))): o.paste(im.resize((cw,ch),3),(i*(cw+8),26)); d.text((i*(cw+8)+6,7),l,fill=(255,255,120))
    o.save(R+f'final_{n}.jpg',quality=90); os.remove(t); print(n,c.size)
