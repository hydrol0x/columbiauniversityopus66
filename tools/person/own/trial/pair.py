# pair.py OUT.jpg x0 y0 x1 y1 PICTURE...: the same cut out of several pictures, side by side, and how far the first two differ
import sys
from PIL import Image
import numpy as np
o,b,f=sys.argv[1],tuple(map(int,sys.argv[2:6])),sys.argv[6:]; im=[Image.open(q).convert('RGB').crop(b) for q in f]; w,h=im[0].size; s=Image.new('RGB',(w*len(im)+4*(len(im)-1),h))
for k,q in enumerate(im): s.paste(q,(k*(w+4),0))
s.save(o,quality=92)
if len(im)>1: d=np.abs(np.asarray(im[0]).astype(int)-np.asarray(im[1])); print('mean difference %.2f, 95%% %.0f, 99%% %.0f, of 255'%(d.mean(),*np.percentile(d,[95,99])), 'means',np.asarray(im[0]).mean((0,1)).round(1),np.asarray(im[1]).mean((0,1)).round(1))
