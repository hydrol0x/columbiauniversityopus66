# rg.py PIC W 'name fx0 fy0 fx1 fy1 ox0 oy0 ox1 oy1' ... : means, coordinates of a picture W wide (side by side: ours counted from the middle)
import cv2,numpy as np,sys
D='/tmp/claude-0/s/948675706019/scratchpad/steps4k/'; i=(cv2.imread(D+sys.argv[1]+'.jpg')[:,:,::-1]/255.)**2.2; k=i.shape[1]/float(sys.argv[2]); W=i.shape[1]//2
for r in sys.argv[3:]:
    n,*b=r.split(); b=[float(x) for x in b]; f,o=(i[int(b[a+1]*k):int(b[a+3]*k),int(b[a]*k)+s:int(b[a+2]*k)+s].reshape(-1,3).mean(0) for a,s in ((0,0),(4,W))); print('%-9s film %s %.2f %.2f ours %s %.2f %.2f ratio %s'%(n,f.round(3),f[0]/f[1],f[1]/f[2],o.round(3),o[0]/o[1],o[1]/o[2],(f/o).round(2)))
