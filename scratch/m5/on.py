import cv2,numpy as np
P='/tmp/claude-0/s/948675706019/scratchpad/m5/'; L=lambda d,n:cv2.imread(f'{P}{d}/{n}.jpg').astype(np.float32); B=lambda a:cv2.GaussianBlur(a,(0,0),6)
for v in 'cwalk lawn paul above gate revson broad low'.split():
    a,b,o=L('Enew',v),L('Enew',v),L('Eold',v); r=lambda x,y:np.sqrt(((x-y)**2).mean())
    d=(B(a)-B(o)).mean(2); print('%-7s new-new2 %.2f  new-old %.2f | blurred: new-new2 %.2f new-old %.2f, mean %+.2f, 1st/99th %+.1f %+.1f'%(v,r(a,b),r(a,o),r(B(a),B(b)),r(B(a),B(o)),d.mean(),*np.percentile(d,[1,99])))
