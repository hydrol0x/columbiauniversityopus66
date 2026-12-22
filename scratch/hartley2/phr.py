import numpy as np
from ph import basis
t=np.load('ph.npy')
def hit(ax,val,X,Y):   # zoom-picture pixel -> plane
    u,v=310+X/8,Y/8; d=np.array([(u-512)/t[6],(v-317.5)/t[6],1])@basis(t[3],t[4],t[5]); k=(val-t['xyz'.index(ax)])/d['xyz'.index(ax)]; return np.round(t[:3]+k*d,2)
if __name__=='__main__':
    print('strip',[hit('x',117.1,X,Y).tolist() for X,Y in ((721,335),(738,345),(712,1090),(728,1100),(716,700),(735,700))])
    print('corner strip S side',[hit('y',-237.34,X,Y).tolist() for X,Y in ((356,300),(410,300),(345,900),(400,900))],'E side',[hit('x',117.1,X,Y).tolist() for X,Y in ((410,300),(435,300),(402,900),(425,900))])
    print('belts S wall z',[hit('y',-237.34,200,Y).tolist() for Y in (455,478,498,520,625,650,80,100,1040)])
    print('belts E wall',[hit('x',117.1,X,Y).tolist() for X,Y in ((430,463),(430,485),(430,505),(430,520),(430,635),(430,655),(430,90),(430,1050))])
    print('attic row',[hit('x',117.1,X,Y).tolist() for X,Y in ((452,30),(483,30),(500,70),(525,75),(542,105),(570,115),(596,150),(625,165),(640,190),(660,205),(675,215),(702,230),(742,290),(766,300),(782,320),(800,330),(812,345),(830,355),(852,375),(872,390),(884,400),(898,408),(905,415),(930,430))])
    print('attic z', [hit('x',117.1,X,Y).tolist() for X,Y in ((555,85),(555,155),(688,195),(688,250),(820,325),(820,375))])
    for x in (107,109,111,113,115,116.5): print('chimney at x',x,hit('x',x,905,155),hit('x',x,960,155),hit('x',x,930,300))
