import cv2,numpy as np
T='/tmp/claude-0/s/948675706019/scratchpad/texmetal/k2/'; lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
# boxes in units of the 850 px wide half picture shown in g26 (x0,y0,x1,y1); first box of each side = stone reference
B={'pts984':dict(film=[(30,275,150,310),(400,310,470,390),(395,412,470,455)],ours=[(30,275,150,310),(320,280,430,330),(320,400,420,440)]),
 'pts992':dict(film=[(60,190,250,225),(300,225,390,300),(300,335,400,375)],ours=[(60,190,250,225),(250,205,390,250),(240,350,350,385)]),
 'lion432':dict(film=[(735,20,800,45),(290,85,370,130),(255,160,430,230),(290,240,390,320),(300,340,410,420),(230,440,440,470)],ours=[(735,20,800,45),(380,165,420,190),(335,230,460,290),(340,300,450,350),(355,370,450,450),(300,460,480,476)])}
for k,b in B.items():
    i=cv2.imread(T+k+'.jpg')[...,::-1]/255.; w=i.shape[1]//2; f=w/850
    for n,a in(('film',i[:,:w]),('ours',i[:,w:])):
        ref=None
        for q in b[n]:
            x0,y0,x1,y1=[int(v*f) for v in q]; p=a[y0:y1,x0:x1].reshape(-1,3); m=np.median(p,0); g=p.mean(1); lo,hi=np.percentile(g,[10,90]); l=lin(m); 
            H=lin(np.median(p[g>=hi],0)); Lo=lin(np.median(p[g<=lo],0))
            if ref is None: ref=l; print(k,n,'stone',(m*255).astype(int)); continue
            print('   ',q,(m*255).astype(int),'x stone',(l/ref).round(2),'bright 10%',(H/ref).round(2),'dark 10%',(Lo/ref).round(2))
