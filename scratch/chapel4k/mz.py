# mz.py PIC scale name fx0 fy0 fx1 fy1 ox0 oy0 ox1 oy1 ...: boxes on the picture reduced by scale (ours: y counted from its own top); mean colour, factor, tint factor
import sys,cv2,numpy as np
i=cv2.imread(sys.argv[1])[...,::-1].astype(np.float32)/255; L=np.where(i<=.04045,i/12.92,((i+.055)/1.055)**2.4); k=float(sys.argv[2]); a=sys.argv[3:]
for q in range(0,len(a),9):
    b=[int(float(x)/k) for x in a[q+1:q+9]]; f=L[b[1]:b[3],b[0]:b[2]].mean((0,1)); o=L[2160+b[5]:2160+b[7],b[4]:b[6]].mean((0,1)); print('%-10s'%a[q],f.round(3),o.round(3),'x',(f/o).round(2),'tint',((f/o)**.4545).round(2))
