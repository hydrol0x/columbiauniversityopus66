from PIL import Image
import numpy as np, sys, os
a,b=sys.argv[1:3]
for f in sorted(os.listdir(a)):
    if not os.path.exists(b+'/'+f) : continue
    x=np.asarray(Image.open(a+'/'+f)).astype(float); y=np.asarray(Image.open(b+'/'+f)).astype(float); d=np.abs(x-y)
    print(f, 'mean',round(d.mean(),3),'p99',np.percentile(d,99),'max',d.max(), 'mean colour diff',(y-x).mean((0,1)).round(2))
