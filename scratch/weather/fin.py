import cv2,numpy as np,sys
def parts(f,w,h):
    i=cv2.imread(f); z=2 if w<700 else 1; w*=z; h*=z
    return ([i[n*(h+8):n*(h+8)+h] for n in range(3)] if w>h*1.2 else [i[:,n*(w+8):n*(w+8)+w] for n in range(3)]),z
def out(name,f,w,h,x=0,y=0,cw=None,ch=None):
    P,z=parts(f,w,h); cw=(cw or w)*z; ch=(ch or h)*z; x*=z; y*=z; P=[p[y:y+ch,x:x+cw] for p in P]; v=cw>ch*1.2; g=np.zeros((10,cw,3),'u1') if v else np.zeros((ch,10,3),'u1'); m=[]
    for p in P: m+=[p,g]
    i=(np.vstack if v else np.hstack)(m[:-1]); cv2.imwrite('final_%s.jpg'%name,i,[1,93]); print(name,i.shape)
if sys.argv[1]=='C':
    out('butler1884','ba_C_0.jpg',2400,1500,1100,400,1300,1000); out('kent1248','ba_C_1.jpg',1600,640); out('johnjay1504','ba_C_2.jpg',1300,700); out('schermerhorn760','ba_C_3.jpg',900,1500,0,0,900,1000)
elif sys.argv[1]=='A':
    out('butler1884','ba_A_0.jpg',2400,1500,1100,400,1300,1000); out('lowsteps240','ba_A_1.jpg',2400,1500,1560,600,840,700); out('chapel900','ba_A_2.jpg',1000,1000); out('bench400','ba_A_3.jpg',1000,500); out('kent1248','ba_A_4.jpg',1600,640); out('lowcheek216','ba_A_5.jpg',500,760); out('johnjay1504','ba_A_6.jpg',1300,700); out('lawsoffit1100','ba_A_7.jpg',1400,700)
else:
    out('flagped344','ba_B_0.jpg',820,420); out('schermerhorn760','ba_B_1.jpg',900,1500,0,0,900,1000); out('lowlamp300','ba_B_2.jpg',1500,1300,500,300,700,900); out('hamilton800','ba_B_3.jpg',440,1100); out('lion440','ba_B_4.jpg',1100,480)
