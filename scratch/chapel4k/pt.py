# pt.py PAIR name fx0 fy0 fx1 fy1  ox0 oy0 ox1 oy1 (coordinates of the 1817 px wide view) ...: mean colour film, ours, factor in linear light
import sys,cv2,numpy as np
i=cv2.imread(sys.argv[1])[:,:,::-1].astype(float)/255; k=i.shape[1]/1817; a=sys.argv[2:]
lin=lambda x:np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)
for q in range(0,len(a),9):
    n=a[q]; b=[int(float(x)*k) for x in a[q+1:q+9]]; f=lin(i[b[1]:b[3],b[0]:b[2]]).mean((0,1)); o=lin(i[b[5]:b[7],b[4]:b[6]]).mean((0,1))
    s=lambda v:(np.where(v<.0031,v*12.92,1.055*v**(1/2.4)-.055)*255).round().astype(int)
    print('%-14s film %s ours %s  x %s'%(n,s(f),s(o),np.round(f/o,2)))
