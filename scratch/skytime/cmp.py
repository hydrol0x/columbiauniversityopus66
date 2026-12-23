import cv2,glob,os
W='/tmp/claude-0/s/948675706019/scratchpad/skytime/'
for f in sorted(glob.glob(W+'base/*.jpg')):
    g=f.replace('/base/','/now/'); a=cv2.imread(f).astype(int); b=cv2.imread(g).astype(int); d=abs(a-b); print(os.path.basename(f), d.mean().round(3), d.max(), end=' | ')
print()
