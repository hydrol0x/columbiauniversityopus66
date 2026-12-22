import sys,cv2,numpy as np
def g(f,x0,y0,x1,y1,k,st=20):
    im=cv2.imread(f)[y0:y1,x0:x1]; o=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    for u in range((x0+st-1)//st*st,x1,st): cv2.line(o,((u-x0)*k,0),((u-x0)*k,o.shape[0]),(0,200,200),1); cv2.putText(o,str(u),((u-x0)*k+2,11),0,.4,(0,0,255),1)
    for w in range((y0+st-1)//st*st,y1,st): cv2.line(o,(0,(w-y0)*k),(o.shape[1],(w-y0)*k),(0,200,200),1); cv2.putText(o,str(w),(2,(w-y0)*k-2),0,.4,(0,0,255),1)
    return o
if __name__=='__main__':
    out,k,box=sys.argv[1],int(sys.argv[2]),[int(q) for q in sys.argv[3].split(',')]; cv2.imwrite(out,np.vstack([g(f,*box,k) for f in sys.argv[4:]]))
