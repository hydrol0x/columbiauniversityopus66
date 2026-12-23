from m import *
from scipy.optimize import brentq
def sym(k,uL,vL,uR,vR,xc=-31.515):
    f=lambda o:(m(k,'C',uL,vL,o)[0]+m(k,'C',uR,vR,o)[0])/2-xc
    g=lambda o: f(o)
    os=np.linspace(-1,8,181); fs=[g(o) for o in os]; i=int(np.argmin(np.abs(fs))); o=os[i]; a=m(k,'C',uL,vL,o);b=m(k,'C',uR,vR,o); return 'off %.2f half %.2f zL %.2f zR %.2f'%(o,(b[0]-a[0])/2,a[1],b[1])
if __name__=='__main__':
    D=lambda x,y:(1480+x/1183*480, 2000+y/2576*1050)      # displayed coords of p1.jpg
    S=lambda n,a,b: print('%-26s'%n,sym('A',*D(*a),*D(*b)))
    S('2F cornice ends',(498,418),(908,343)); S('2F pilaster outer',(532,480),(887,470)); S('2F archi outer',(577,490),(815,450)); S('2F opening',(625,540),(775,520)); S('panel frieze tablet',(357,1100),(695,1050)); S('upper block over cornice',(565,270),(845,215)); S('scrolls',(560,330),(860,275)); S('corona',(255,1015),(1000,968)); S('blocking',(410,1000),(1000,950)); S('low steps1',(85,2015),(1005,2000)); S('lamps',(293,1900),(630,1900)); S('globe',(293,1515),(630,1503)); S('column',(411,1700),(751,1700)); S('door jamb in',(605,1500),(698,1500)); S('door frame out',(570,1300),(807,1300)); S('pedestal piers top',(0,1750),(1005,1750)); S('strips double',(438,300),(892,300)); S('strips split',(510,300),(922,300)); S('balustr ped',(325,930),(880,900)); S('stylobate',(330,1950),(830,1940))
    S('piers x', (225,1850),(1030,1850))
