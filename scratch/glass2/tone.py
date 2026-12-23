# tone.py VARIANTS : mean colour (linear) of the glass in some windows of the picture, film against variants
import sys,cv2,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); A=sys.argv[1:]; sys.argv=['x']
import film as F
S='/tmp/claude-0/s/948675706019/scratchpad/glass2/'
R={'uris552a':('tour:552',(1470,120,1545,500)),'uris552b':('tour:552',(1750,170,1900,420)),'law1052':('tour:1052',(900,0,1500,300)),'law1052r':('tour:1052',(1500,0,1880,500)),'lern2008up':('tour:2008',(1250,100,1700,330)),'lern2008mid':('tour:2008',(850,330,1300,560)),'lern2008low':('tour:2008',(800,700,1300,900)),'lern1948':('tour:1948',(480,330,1160,640))}
for k,(q,(x0,y0,x1,y1)) in R.items():
    f,s=F.view(q); im=cv2.resize(F.film(f,s),(1920,1080),interpolation=cv2.INTER_AREA); out=[]
    for n,i in [('film',im)]+[(v,cv2.imread(S+v+f'/{f}_{int(s):04d}.png')) for v in A]:
        if i is None: continue
        c=i[y0:y1,x0:x1].astype(np.float32)/255; m=np.ones(c.shape[:2],bool)
        if k.startswith('law'): m=(c[...,0]-c[...,2]>.10)
        l=cv2.cvtColor(c,cv2.COLOR_BGR2LAB)[m]; out.append(f'{n} L{l[:,0].mean():.0f} a{l[:,1].mean():.0f} b{l[:,2].mean():.0f} sd{l[:,0].std():.0f} {m.mean()*100:.0f}%')
    print(k,' | '.join(out))
