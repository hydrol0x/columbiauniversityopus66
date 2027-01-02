# cut.py FRAMES FPS W H OUT: joins the frames of all shots (in the order of their letters), titles over the last one, end card, music
import sys,glob,os,subprocess,re
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D,fps,W,H,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; T=os.path.dirname(os.path.abspath(__file__))
WIDE=1.06; PRE=3.0; DUR=dict(a=6,b=12,c1=6,c2=9,d=12,e=6,f=6,g=6,h=6,i=6,j=21,k=9,l=9); END=6.0      # all cuts on a half bar of the music (1.5 s)
if os.environ.get('SKIP'): DUR={k:v for k,v in DUR.items() if glob.glob(f'{D}/{k}_*_*.jpg')}      # only the shots that are there, the title over the last of them
LIFT=[int(255*(v/255)**.78+.5) for v in range(256)]*3; TI=list(DUR)[-1]; bar=round((H-W/2.39)/2)
def face(w,px):      # Inter where it is installed, else a plain font of the system
    for f in (f'/usr/share/fonts/opentype/inter/InterDisplay-{w}.otf','/System/Library/Fonts/HelveticaNeue.ttc','/System/Library/Fonts/Helvetica.ttc','DejaVuSans.ttf'):
        try: return ImageFont.truetype(f,px,index=(7 if w=='Light' else 0) if f.endswith('Neue.ttc') else 0)
        except OSError: pass
    return ImageFont.load_default(px)
def spaced(d,y,t,font,track,fill):
    w=sum(d.textlength(c,font=font) for c in t)+track*(len(t)-1); x=(W-w)/2
    for c in t: d.text((x,y),c,font=font,fill=fill,anchor='lm'); x+=d.textlength(c,font=font)+track
def card(lines):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for y,t,f,s,tr,a in lines: spaced(d,y*H,t,face(f,round(s*H)),tr*H,(255,255,255,a))
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(H*.012)).point(lambda v:min(255,int(v*.9)))); return Image.alpha_composite(sh,im)
pre=card([(.5,'ALL FOOTAGE CAPTURED IN GAME','Light',.036,.012,255)])
title=card([(.47,'COLUMBIA UNIVERSITY','Light',.080,.020,255)])
end=card([(.46,'COLUMBIA UNIVERSITY','Light',.060,.016,255),(.56,'Walk it yourself','Regular',.027,.002,220),(.90,'Unofficial recreation, not affiliated with Columbia University','Regular',.018,.001,150)])
def whole(f):      # a picture of the whole size, or the strip between the bars drawn a little too wide (tools/trailer/size.py)
    im=Image.open(f).convert('RGB'); w,h=im.size
    if w/h<2: return im.resize((W,H),Image.LANCZOS)
    o=Image.new('RGB',(W,H)); a=w*(1-1/WIDE)/2; b=h*(1-1/WIDE)/2; o.paste(im.resize((W,H-2*bar),Image.LANCZOS,box=(a,b,w-a,h-b)),(0,bar)); return o
def soft(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def over(im,c,a):
    if a<=0: return im
    c=c.copy(); c.putalpha(c.split()[3].point(lambda v:int(v*a))); return Image.alpha_composite(im.convert('RGBA'),c).convert('RGB')
cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',os.environ.get('MUSIC',T+'/music.wav'),'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf',os.environ.get('CRF','17'),'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE); n=0; total=sum(DUR.values()); miss=[]; last=None
for i in range(round(PRE*fps)):
    t=i/fps; p.stdin.write(over(Image.new('RGB',(W,H)),pre,soft((t-.2)/.6)*(1-soft((t-PRE+.6)/.5))).tobytes())
for k,dur in DUR.items():
    fs=sorted(glob.glob(f'{D}/{k}_*_*.jpg')); m=round(dur*fps)
    if not fs: miss.append(k)
    for i in range(m):
        t=n/fps; im=whole(fs[min(len(fs)-1,int(i*len(fs)/m))]) if fs else Image.new('RGB',(W,H),(20,20,24))
        if bar>0: im.paste((0,0,0),(0,0,W,bar)); im.paste((0,0,0),(0,H-bar,W,H))
        if k=='l': im=im.point(LIFT)      # the night as an eye used to the dark sees it
        if k==TI: q=soft((i/fps-min(3.,dur*.33))/1.4); im=over(Image.eval(im,lambda v:int(v*(1-.25*q))) if q>0 else im,title,q)      # first the city alone, then it goes down a little behind the letters
        g=soft(t/.9)*(1-soft((t-(total-.8))/.8))
        if g<1: im=Image.eval(im,lambda v:int(v*g))
        p.stdin.write(im.tobytes()); n+=1
for i in range(round(END*fps)):
    t=i/fps; p.stdin.write(over(Image.new('RGB',(W,H)),end,soft((t-.3)/.8)*(1-soft((t-END+.9)/.8))).tobytes())
p.stdin.close(); print('rc',p.wait(),'missing',miss,round(PRE+total+END,1),'s')
