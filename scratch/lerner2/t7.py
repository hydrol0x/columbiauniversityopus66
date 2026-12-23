from t4 import *
# a line of slope .06 along x: for each view give z0 (height at x=-99.3) as function of y
def z0(o,y): p=on(*o,1,y); return round(float(p[2]-.06*(p[0]+99.3)),2)
def row(n,k,X,Y): print(f'{n:22s}{k}',[(y,z0(ob(k,X,Y),y)) for y in (-197.25,-197.7,-198.1,-198.5,-199.,-199.5,-200)])
row('r2 outer bottom','t86',900,630); row('r2 chord1','t86',900,712); row('r2 chord2','t86',900,812)
row('r3 outer bottom','t86',2320/1.4947-669,420/1.4947); 
f=lambda X,Y:((2100+X/1.9-1000)/1.4947,(Y/1.9)/1.4947)
row('r3 outer bot','t86',*f(700,415)); row('r3 chord1','t86',*f(700,510)); row('r3 thin','t86',*f(700,570)); row('r3 led','t86',*f(700,632)); row('r3 chord2','t86',*f(700,650))
g=lambda X,Y:((1200+X/.90476)*.5278,(Y/.90476)*.5278)
row('r1 outer bot','t94',*g(2000,400) if 0 else g(1300,345)); row('r1 chord1','t94',*g(1300,525)); row('r1 led','t94',*g(1000,602)); row('r1 chord2','t94',*g(1000,672))
print('--')
h=lambda px,py:((px-1100)*1.2667,(py-100)*1.2667)
row('r2 beam top','t60',*h(2150,1062)); row('r2 beam bottom','t60',*h(2150,1072)); row('r2 chord1','t60',*h(2150,1108)); row('r2 bottom','t60',*h(2200,1149)); row('r2 bottom','t60',*h(1960,1130)); row('r2 led','t60',*h(1935,1114))
