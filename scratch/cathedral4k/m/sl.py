import numpy as np, cv2, sys
P=np.load('pts.npy')
def slices(out,x0,y0,x1,y1,s,zs,step=1):
    ims=[]
    for a,b in zs:
        k=(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1)&(P[:,2]>a)&(P[:,2]<b); Q=P[k]; W=int((x1-x0)*s);H=int((y1-y0)*s); im=np.zeros((H,W,3),np.uint8)
        c=cv2.applyColorMap((np.clip((Q[:,2]-a)/(b-a),0,1)*255).astype(np.uint8),cv2.COLORMAP_TURBO)[:,0]; i=((y1-Q[:,1])*s).astype(int); j=((Q[:,0]-x0)*s).astype(int); im[i,j]=c
        for d in ((0,1),(1,0),(1,1)): im[np.clip(i+d[0],0,H-1),np.clip(j+d[1],0,W-1)]=c
        for g in range(int(np.ceil(x0/step)*step),int(x1),step): cv2.line(im,(int((g-x0)*s),0),(int((g-x0)*s),H if g%5==0 else 5),(70,70,70),1); g%5==0 and cv2.putText(im,str(g),(int((g-x0)*s)+1,14),0,.4,(255,255,255),1)
        for g in range(int(np.ceil(y0/step)*step),int(y1),step): cv2.line(im,(0,int((y1-g)*s)),(W if g%5==0 else 5,int((y1-g)*s)),(70,70,70),1); g%5==0 and cv2.putText(im,str(g),(1,int((y1-g)*s)-1),0,.4,(255,255,255),1)
        cv2.putText(im,f'{a}..{b}',(W//2-30,H-6),0,.6,(255,255,255),1); ims.append(im)
    cv2.imwrite(out,np.hstack(ims))
if __name__=='__main__':
    slices('w1.jpg',155,-462,183,-398,14,[(38,52),(53,56.7),(57.5,62.5),(64,76),(77.5,81),(84,99)])
