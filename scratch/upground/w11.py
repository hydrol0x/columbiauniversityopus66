from w8 import *
import json,math
print(json.load(open(S+'lens.json')))
for f,t in (('feb21','392'),('feb21','346'),('tour','418')):
    c,_=dray(f,t,0,0); print(f,t,'F',v.focal(c[5]))
def ang(f,t,a,b):
    _,p=dray(f,t,*a); _,q=dray(f,t,*b); return math.acos(np.dot(p,q)/np.linalg.norm(p)/np.linalg.norm(q))
s=1920/1624
def C(cx,cy,w,x0,y0): h=w*.5625; return lambda x,y:(cx-w/2+(x-x0)*s*w/960,cy-h/2+(y-y0)*s*w/960)
a=C(2750,1450,700,0,457)
for n,p,q in [('roof',(310,632),(480,632)),('onion',(378,540),(423,540)),('box',(352,700),(452,700)),('window w',(405,690),(437,690)),('tip-neck',(395,505),(395,560)),('tip-rooftop',(395,505),(395,590)),('tip-corner tops',(395,505),(395,612)),('tip-eave under',(395,505),(395,655)),('tip-hedge',(395,505),(395,750)),('disc',(135,790),(560,790))]: print(n,round(ang('feb21','392',a(*p),a(*q))*25.2,3))
b=lambda x,y:(2680-350+(x-960)*700/960,1950-700*.5625/2+(y-540)*700/960)
for n,p,q in [('rim',(1112,890),(1725,890)),('body',(1122,935),(1722,935)),('face L',(1185,960),(1410,960)),('face R',(1410,960),(1650,960)),('rim h',(1430,870),(1430,915)),('to bottom',(1430,870),(1430,1070)),('to arch',(1430,870),(1430,945))]: print(n,round(ang('feb21','388',b(*p),b(*q))*9.6,3))
g=lambda x,y:(390-320+x*640/960,1160-180+y*640/960)
z=lambda x,y:(390-320+(x-960)*640/960,960-180+y*640/960)
for n,p,q in [('torus r edge-lip',(388,460),(455,460)),('edge-bead',(388,460),(633,460)),('edge-tor2',(388,460),(557,460)),('edge-pierced',(388,460),(660,460)),('edge-neck',(388,460),(700,460))]: print(n,round(ang('feb21','346',g(*p),g(*q))*10.12,3))
for n,p,q in [('tor2-collar',(1517,460),(1595,460)),('tor2-ring',(1517,460),(1630,460)),('tor2-crownfoot',(1517,460),(1635,460)),('tor2-pole roll',(1517,460),(1660,460)),('tor2-pole',(1517,460),(1692,460)),('tor2-neck min',(1517,460),(1668,460))]: print(n,round(ang('feb21','346',z(*p),z(*q))*10.12,3))
for n,y in [('torus bot',525),('torus top/band',405),('lip',378),('bead bottom',265),('bead',245),('reel top',225),('pierced top',190),('tor2 bot',190),('tor2 eq',145),('tor2 top',90)]: print(n,round(ang('feb21','346',g(700,525),g(700,y))*9.4,3))
for n,y in [('tor2 bot',490),('eq',450),('top',385),('neck',340),('ring bot',298),('ring top',265),('crown foot',262),('crown top',165),('roll bot',158),('roll top',95)]: print(n,round(ang('feb21','346',z(1750,490),z(1750,y))*9.6,3))
