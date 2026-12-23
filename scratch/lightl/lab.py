import cv2,numpy as np,sys
def lab(im,b): x0,y0,x1,y1=b; p=cv2.cvtColor((im[y0:y1,x0:x1]/255.).astype(np.float32),cv2.COLOR_BGR2LAB).reshape(-1,3); return ' '.join('%4.0f'%v for v in np.median(p,0))
def pct(im): L=cv2.cvtColor((im/255.).astype(np.float32),cv2.COLOR_BGR2LAB)[...,0]; return ' '.join('%3.0f'%v for v in np.percentile(L,[5,10,25,50,75,90,95]))
