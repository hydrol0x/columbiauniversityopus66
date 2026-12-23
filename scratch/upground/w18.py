from w8 import *
R=lambda f,t,p:(lambda c,d:(np.array(c[:3],float),d/np.linalg.norm(d)))(*dray(f,t,*p))
def onz(r,z): o,d=r; t=(z-o[2])/d[2]; return (o+d*t).round(2)[:2]
c=lambda x,y:(x*4,(y-540)*4)
r=R('feb21','380',(0,0)); print('cam380',r[0].round(2))
for n,x,y in [('near rhodo base L',800,975),('near rhodo mid base',870,1000),('bench front L',750,945),('bench R',808,938),('post sign',743,950),('lamp1',883,1000),('lamp2',661,922),('red plant',722,918),('far rhodo L',632,900),('hedge end',610,905)]: print(n,onz(R('feb21','380',c(x,y)),46.35))
for x in (690,740,800,830,890): a=R('feb21','380',c(x,858)); print('top ray',x,[ (a[0]+a[1]*d).round(2).tolist() for d in (8,14,20)])
