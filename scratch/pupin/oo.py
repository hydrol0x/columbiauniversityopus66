from pose import *
def go(sr,cam,out,X0,X1,Z0,Z1,Y,ppm,k=4,g=1,lab=5,gam=1.0):
    a=cv2.imread(sr) if isinstance(sr,str) else sr; o=ortho(a,cam,cont(X0,X1,Z0,Z1,Y,ppm),k); o=(255*(o/255.)**gam).astype(np.uint8); cv2.imwrite(out,grid(o,X0,Z1,ppm,g,lab))
if __name__=='__main__':
    c=json.load(open('p509.json'))
    go('sr509.png',c,'w1.jpg',-91.5,-76,64.5,81,179.85,75); go('sr509.png',c,'w2.jpg',-91.5,-76,46,62,179.85,75)
    go('sr509.png',c,'e1.jpg',-50,-33.5,64.5,81,179.85,75); go('sr509.png',c,'m1.jpg',-77.2,-61.5,64.5,81,182.85,75); go('sr509.png',c,'m2.jpg',-63,-48,64.5,81,182.85,75); go('sr509.png',c,'m3.jpg',-77.2,-61.5,46,62,182.85,75)
