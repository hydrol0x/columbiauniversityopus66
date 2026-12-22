import cv2,numpy as np,sys
def go(f):
    a=cv2.imread(f); w=2560; F,O=a[:,:w],a[:,w:]
    def p(n,x0,y0,x1,y1):
        x0+=833; x1+=833; q=lambda t:(np.percentile(t.mean(2),(10,50,90)).round().astype(int).tolist(),t.reshape(-1,3).mean(0)[::-1].round().astype(int).tolist()); print('%-10s film'%n,*q(F[y0:y1,x0:x1].astype(float)),'| ours',*q(O[y0:y1,x0:x1].astype(float)))
    p('block',200,900,500,960); p('marble',50,770,640,850); p('bell',470,540,530,620); p('shin',370,520,420,620); p('lapL',260,440,320,600); p('breast',300,300,390,350); p('stool',260,690,440,702); p('plinth',60,737,630,750); p('post',125,600,160,690); p('panelL',190,480,240,600); p('armR',540,250,570,300)
for f in sys.argv[1:]: print(f); go(f)
