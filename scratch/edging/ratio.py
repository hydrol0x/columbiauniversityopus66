# ratio.py TAG : stone against the paving beside it, film and ours, linear light; boxes in panel coordinates of mm.py crops (u=420+3.571x, v=1000+3.571y)
import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; src=open(S+'film.py').read(); exec(src.split("\ndef main(")[0])
tag=sys.argv[1]
B={ # sec: (film box with stone, film paving box, ours box with stone, ours paving box)
 300:((100,250,140,70),(250,230,60,40),(200,170,160,90),(330,190,50,40)),
 330:((130,240,90,80),(220,240,60,40),(150,190,120,120),(280,200,60,40)),
 712:((200,120,300,50),(300,190,60,40),(150,110,400,60),(250,190,60,40)),
 1304:((60,250,360,80),(200,200,60,30),(200,250,250,75),(200,220,60,30)),
 164:((400,290,60,45),(600,280,60,20),(100,230,400,70),(500,280,60,30)),
 806:((60,250,500,50),(200,232,80,20),(60,240,400,50),(200,238,80,8)),
 1232:((60,205,440,60),(150,280,80,30),(60,205,440,60),(150,280,80,30)),
 398:((30,240,140,60),(300,250,60,40),(160,200,260,90),(480,230,60,40)),
}
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
R=[]
for s,(fs,fp,os_,op) in B.items():
    row=[]
    for im,q,b in ((film('tour',str(s)),fs,fp),(cv2.imread(f'{S}edging/r/{tag}_tour_{s}.jpg'),os_,op)):
        L=lin(im[...,::-1].astype(np.float32)/255); bx=lambda b:[int(v*3.571) for v in b]
        x,y,w,h=bx(b); pv=L[1000+y:1000+y+h,420+x:420+x+w].reshape(-1,3).mean(0); X,Y,W,H=bx(q); A=L[1000+Y:1000+Y+H,420+X:420+X+W]; C=cv2.blur(A,(9,9)); lum=C@np.float32([.3,.59,.11]); pl=pv@np.float32([.3,.59,.11])
        m=((C[...,0]/C[...,1])<.80*pv[0]/pv[1])&(lum>(1.15 if s in(1304,164) else 1.02)*pl)&(C[...,1]>C[...,2]*(.5 if s in (1304,1232) else .8)); m=cv2.erode(m.astype(np.uint8),np.ones((9,9)))>0
        st=np.median(A[m],0) if m.sum()>200 else np.zeros(3)+1e-3; row+=[st,pv]; V=im[1000+Y:1000+Y+H,420+X:420+X+W]; V[m]=(0,255,0); cv2.rectangle(im,(420+x,1000+y),(420+x+w,1000+y+h),(255,255,0),3); R.append(cv2.resize(im[1000:2200,420:3420],(750,300),interpolation=cv2.INTER_AREA))
    f=row[0]/row[1]; o=row[2]/row[3]; print(s,'film',np.round(f,2),'ours',np.round(o,2),'film/ours',np.round(f/o,2),'| stone f',np.round(row[0]/row[0].mean(),2),'o',np.round(row[2]/row[2].mean(),2),'| brick f',np.round(row[1],3),'o',np.round(row[3],3))
cv2.imwrite(S+'edging/t2.jpg',np.vstack([np.hstack(R[i:i+4]) for i in range(0,len(R),4)]))
