from PIL import Image
import os
os.chdir('/tmp/claude-0/s/948675706019/scratchpad/edge')
o=Image.new('RGB',(1924,2172))
for i,n in enumerate('abcdefgh'):
    im=Image.open(f'h4/{n}.jpg').convert('RGB').resize((960,540),Image.LANCZOS); o.paste(im,((i%2)*964,(i//2)*544))
o.save('h4s.jpg',quality=90)
