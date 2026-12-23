import cv2,numpy as np
T='/tmp/claude-0/s/948675706019/scratchpad/texstone/'; B=(1,2,4,8,16)
X={'jj1504':((100,125,400,85),(95,122,400,90)),'jour1884 pier':((345,100,190,160),(350,100,170,160)),'lew2226':((385,20,180,150),(400,60,165,140)),'conc492':((300,150,260,100),(300,165,260,100)),'phil976':((368,40,55,220),(45,10,50,240)),'ham1396':((230,220,150,40),(330,225,110,40))}
R={'a0':[],'a4':[]}
for n,(f,o) in X.items():
    l={}
    for d in ('fc','a0','a4'):
        i=cv2.imread(f'{T}{d}/{n.split()[0]}.jpg'); k=i.shape[1]/575; g=np.log((cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype(np.float32)/255)**2.2+.004); x,y,w,h=[int(q*k) for q in (f if d=='fc' else o)]; p=g[y:y+h,x:x+w]; l[d]=np.array([float((cv2.GaussianBlur(p,(0,0),a)-cv2.GaussianBlur(p,(0,0),2*a)).std()) for a in B])
    print(f'{n:14s} film',np.round(l['fc']*100,1),'| before/film',np.round(l['a0']/l['fc'],2),'| after/film',np.round(l['a4']/l['fc'],2)); R['a0'].append(l['a0']/l['fc']); R['a4'].append(l['a4']/l['fc'])
print('median before',np.median(R['a0'],0).round(2),'after',np.median(R['a4'],0).round(2))
