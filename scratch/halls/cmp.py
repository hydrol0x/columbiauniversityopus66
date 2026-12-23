"""cmp.py IMG x,y,w,h[;x2,y2] ... : mean colour of a patch in the film half and in ours of an mc picture (coordinates in the film half; second pair: place in our half)"""
import cv2,sys
im=cv2.imread(sys.argv[1]); H,W=im.shape[:2]; v=im.shape[1]>1.0*0 
for a in sys.argv[2:]:
    n,a=a.split('='); p=a.split(';'); x,y,w,h=[int(float(q)) for q in p[0].split(',')]; stacked=sys.argv[1].endswith('#')
    side=W//2 if W==1920 and H<W else 0; ox,oy=(side,0) if side else (0,H//2)
    if len(p)>1: x2,y2=[int(float(q)) for q in p[1].split(',')]
    else: x2,y2=x,y
    f=im[y:y+h,x:x+w].reshape(-1,3).mean(0)[::-1]; o=im[y2+oy:y2+oy+h,x2+ox:x2+ox+w].reshape(-1,3).mean(0)[::-1]; print(f'{n:14s} film {f.round().astype(int)} ours {o.round().astype(int)} ratio {(f/o).round(2)}')
