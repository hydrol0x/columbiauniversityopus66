import sys; from PIL import Image
RB='/tmp/claude-0/s/948675706019/scratchpad/riverbuild/'; PH='/tmp/claude-0/s/948675706019/scratchpad/riverside/photos/'
d=sys.argv[1]
import glob,os
for n in sys.argv[2:] or [os.path.basename(f)[:-4] for f in glob.glob(d+'/*.png')]:
    g=glob.glob(f'{d}/{n}*.png')+glob.glob(f'{d}/{n}*.jpg'); g=[x for x in g if 'pair_' not in x]
    if not g: continue
    a=Image.open(g[0]).convert('RGB'); n=os.path.basename(g[0])[:-4]
    if not os.path.exists(PH+n+'.jpg'): continue
    b=Image.open(PH+n+'.jpg').convert('RGB').resize((a.width,a.height)); o=Image.new('RGB',(a.width*2+6,a.height)); o.paste(b,(0,0)); o.paste(a,(a.width+6,0)); o.save(f'{d}/pair_{n}.jpg',quality=88); print(f'{d}/pair_{n}.jpg')
