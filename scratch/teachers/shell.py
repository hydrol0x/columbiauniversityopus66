import struct,numpy as np
def load(bins,p='/home/user/columbiauniversityopus66/assets/world/buildings.bin'):
    d=open(p,'rb').read(); o=0; out={}
    def g(f):
        nonlocal o; v=struct.unpack_from('<'+f,d,o); o+=struct.calcsize('<'+f); return v
    def s():
        nonlocal o; n=d[o]; o+=1; r=d[o:o+n].decode(); o+=n; return r
    n,=g('i')
    for _ in range(n):
        b,y,l,z0,z1,cx,cy=g('iiiffff'); nm=[s() for _ in range(4)]; m,=g('i'); S=[]
        for _ in range(m):
            t=chr(d[o]); k=d[o+1]; o+=2; a=np.frombuffer(d,'<i2',k*3,o).reshape(k,3)*.01+[cx,cy,z0]; o+=k*6; S.append((t,a))
        if b in bins: out[b]=(z0,z1,S,nm)
    return out
if __name__=='__main__':
    import cv2
    B={1088704:'Zankel',1059646:'HoraceMann',1083643:'Dodge',1088703:'Russell',1088702:'Macy',1085355:'x',1083644:'Thompson',1088705:'Thorndike',1089233:'court',1059647:'Whittier'}
    L=load(B); ppm=14; x0,y0,x1,y1=-122,224,124,296; im=np.full((int((y1-y0)*ppm),int((x1-x0)*ppm),3),255,np.uint8)
    P=lambda a:np.stack([(a[:,0]-x0)*ppm,(y1-a[:,1])*ppm],1).astype(np.int32)
    for b in L:
        z0,z1,S,nm=L[b]; print(b,B[b],round(z0,2),round(z1,2),len(S),nm)
        for t,a in S:
            if t!='R': continue
            z=a[:,2]; c=int(max(0,min(255,(z.mean()-35)*5))); col=cv2.applyColorMap(np.uint8([[c]]),cv2.COLORMAP_JET)[0,0].tolist(); cv2.fillPoly(im,[P(a)],[int(k*.5+127) for k in col]); cv2.polylines(im,[P(a)],True,(0,0,0),1)
        for t,a in S:
            if t!='R': continue
            q=P(a)
            A=abs(np.sum(a[:,0]*np.roll(a[:,1],-1)-a[:,1]*np.roll(a[:,0],-1)))/2
            if A>6:
                c=q.mean(0).astype(int); z=a[:,2]; cv2.putText(im,f'{z.min():.1f}'+('' if np.ptp(z)<.3 else f'-{z.max():.1f}'),(c[0]-24,c[1]+4),0,.36,(0,0,160),1)
    for g in range(-120,124,10): cv2.line(im,(int((g-x0)*ppm),0),(int((g-x0)*ppm),im.shape[0]),(170,170,170),1); cv2.putText(im,str(g),(int((g-x0)*ppm)+2,12),0,.4,(0,130,0),1)
    for g in range(230,296,10): cv2.line(im,(0,int((y1-g)*ppm)),(im.shape[1],int((y1-g)*ppm)),(170,170,170),1); cv2.putText(im,str(g),(2,int((y1-g)*ppm)-2),0,.4,(0,130,0),1)
    cv2.imwrite('shell.png',im); print(im.shape); h=im.shape[1]//2; cv2.imwrite('shellW.png',im[:,:h+60]); cv2.imwrite('shellE.png',im[:,h-60:])
