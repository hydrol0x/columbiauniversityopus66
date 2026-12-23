import sys,cv2,numpy as np
D='/tmp/claude-0/s/948675706019/scratchpad/masonry/lew/'
# picture, name, box in metres of the rect picture: (s0,s1,z0,z1)
def pic(n,s0,z0,mm): im=cv2.imread(D+n); h=im.shape[0]//2; return im[:h],im[h:],s0,z0,mm,h
def avg(p,b): a,c,s0,z0,mm,h=p; x0,x1=[int((v-s0)/mm) for v in b[:2]]; y0,y1=[int(h-(v-z0)/mm) for v in b[3:1:-1]]; return [tuple(int(v) for v in i[y0:y1,x0:x1].reshape(-1,3).mean(0)[::-1]) for i in (a,c)]
e1=pic('e1.jpg',0,60.4,.009); e2=pic('e2.jpg',0,65.6,.009); e3=pic('e3.jpg',17.08,56,.010); e4=pic('e4.jpg',32.08,56,.008)
for n,p,b in (('N frieze',e1,(3,4.3,62.45,62.7)),('N sillcourse',e1,(5,7,63.15,63.22)),('N brick2',e1,(5.4,6.9,63.8,65)),('N brick3',e1,(5.2,7.2,60.6,61.2)),('N blind',e1,(3.7,4.3,60.5,61)),('N rim',e2,(3.1,16,66.75,67.2)),('N corona',e2,(2,16,66.35,66.55)),('N roof',e2,(5,7,67.7,67.95)),('W quoin',e3,(33.6,34.6,57,61)),('W quoin2',e3,(18.8,19.2,57,61.5)),('W brick',e3,(29.2,29.8,58.6,61)),('W frieze',e3,(28.6,29.2,62.55,62.75)),('W stone',e3,(19.7,20.3,61,62)),('W4 frieze',e4,(33.8,34.8,62.5,62.8)),('W4 brick',e4,(38.9,39.8,58.6,61.4))): print('%-12s film %s ours %s'%(n,*avg(p,b)))
