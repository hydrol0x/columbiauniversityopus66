import cv2,sys
def crop(sec,x0,y0,x1,y1,k,out):
    im=cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/all/f_{sec//2+1:04d}.jpg')[y0:y1,x0:x1]; r=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); r=(255*(r/255.)**.55).astype('uint8')
    for x in range((x0+9)//10*10,x1,10): cv2.line(r,((x-x0)*k,0),((x-x0)*k,6 if x%50 else 16),(0,255,255),1); cv2.putText(r,str(x),((x-x0)*k+2,14),0,.4,(0,255,0),1)
    for y in range((y0+9)//10*10,y1,10): cv2.line(r,(0,(y-y0)*k),(6 if y%50 else 16,(y-y0)*k),(0,255,255),1); cv2.putText(r,str(y),(2,(y-y0)*k-2),0,.4,(0,255,0),1)
    cv2.imwrite(out,r)
if __name__=='__main__': a=sys.argv; crop(*map(int,a[1:7]),a[7])
