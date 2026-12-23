from w8 import *
R=lambda f,t,p:(lambda c,d:(np.array(c[:3],float),d/np.linalg.norm(d)))(*dray(f,t,*p))
def onz(r,z): o,d=r; t=(z-o[2])/d[2]; return (o+d*t).round(2)[:2]
def ony(r,y): o,d=r; t=(y-o[1])/d[1]; return (o+d*t).round(2)
k=lambda cu,cv,w,x,y:(cu+(x-480)*w/960,cv+(y-270)*w/960)
a=R('tour','422',k(3200,1850,900,500,300)); b=R('tour','446',(248*3840/812,(2112-1827)*2160/457))
print('cam422',a[0].round(2),'446',b[0].round(2)); print('board',tri([a,b]))
for y in (41,42,43.4,44,46,48): print(y,ony(a,y),ony(b,y))
# base of hoops S edge in 422
print('hoop base', onz(R('tour','422',k(3200,1850,900,30,530)),46.25), onz(R('tour','422',k(3200,1850,900,600,560)),46.25))
# 418: hoops N edge, bins, posts, slabs, sign
c=lambda x,y:k(3150,1500,1500,x,y)
print('cam418',R('tour','418',(0,0))[0].round(2))
for n,p in [('lawn corner',(260,350)),('hoop W end',(288,346)),('hoop E',(955,322)),('post1',(243,313)),('post2',(330,311)),('post3',(413,307)),('bin1 L',(622,297)),('bin1 R',(660,297)),('bin3 R',(775,292)),('wall corner foot',(55,303)),('wall foot R',(900,280)),('slab end',(135,310))]: print(n,onz(R('tour','418',c(*p)),46.25), ony(R('tour','418',c(*p)),67.33))
for n,p in [('sign TL',(92,217)),('sign BR',(115,235)),('coping under',(400,192)),('plinth top',(400,287)),('wall top R',(700,190)),('rail top',(700,140))]: print(n,ony(R('tour','418',c(*p)),67.33))
