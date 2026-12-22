from hit import *
def pr(t,s,u,w,ax,val,c=None):
    r=hit(s,u,w,ax,val); a=(r[1]-40.3) if ax=='x' else (r[0]-64.05); print('%-34s %4d  along %7.2f  z %6.2f  -> %6.2f'%(t,s,a,r[2],M(r[2])))
W=55.45; E=72.65; S=17.65; N=62.96
X=lambda p,u0,sc:u0+p/sc
q=lambda s,u0,v0,sc,pl:(lambda t,x,y,pr_=None:pr(t,s,u0+x/sc,v0+y/sc,*(pl if pr_ is None else (pl[0],pl[1]+pr_))))
a=q(338,190,0,9,('x',W))
a('string1 bottom @e3 right',1165,398); a('string1 top @e3',1165,345); a('tablet3 LB',720,382); a('tablet3 RT',940,275); a('tablet3 LT',715,335); a('tablet3 RB',940,338); a('diamond L',440,408); a('diamond R',555,380); a('diamond T',510,365); a('diamond B',490,425)
a('corn2 soffit/brick top',1165,208); a('corn2 bottom fascia @pier',1200,190); a('corn2 top (proj .5)',1200,80,-.5); a('corn2 top at pier (proj .45)',1480,20,-.45); a('pier string line',1460,290); a('win3 upper bottom(sill)',760,140); a('key3 L',800,450);a('key3 R',860,450); a('win3 top L',712,545); a('win3 top R',940,505)
b=q(338,190,45,9,('x',W)); y0=632
b('win3 sill top L',655,1200-y0); b('win3 sill top R',955,1158-y0); b('win3 sill bot L',655,1222-y0); b('win3 L',705,1000-y0); b('win3 R',940,1000-y0); b('meeting rail',830,985-y0); b('win2 L',85,1000-y0); b('win2 R',272,1000-y0)
c=q(824,300,0,9,('x',E))
c('string1 bottom @e3',1000,215); c('string1 top',1000,162); c('tablet e3 LB',880,142); c('tablet e3 RT',1120,42); c('tablet e2 LB',215,262); c('tablet e2 RT',425,168); c('tab e2 RB',425,225); c('diam L',585,160); c('diam R',705,140); c('diam T',650,122); c('diam B',640,188); c('corn2 soffit',1000,20); c('key L',972,240); c('key R',1025,240)
d=q(314,430,0,9,('y',S))
d('upper win1 L (brick reveal L)',300,400); d('win1 frame L',325,400); d('win1 frame R',558,400); d('brick R',615,400); d('pil1 R',675,400); d('win2 frame L',700,400); d('win2 frame R',920,400); d('pil2 L',975,400); d('pil2 R',1035,400); d('win3 frameL',1050,400); d('win3 frame R',1255,400); d('brick R/pier L',1310,400); d('pier R corner',1475,400)
d('win1 bottom',440,665); d('win1 top',440,185); d('spandrel bottom',440,480); d('spandrel top',440,410); d('pil base top',650,650); d('pil cap top',640,190); d('architrave top',640,150); d('mull L',430,300); d('mull R',450,300); d('meet up',380,300); d('meet low',380,583); d('copper top 480',450,20,-1.05); d('copper bot 480',450,75,-1.05); d('copper top c',850,55,-1.05); d('copper bot c',850,115,-1.05); d('cornice soffit outer c',850,140,-.95); d('corner acr', 100,0,-1.0)
