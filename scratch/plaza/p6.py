from prof import *
for n,a,b in (('tower E',-84.5,-79),('tower W',-94,-88.5)):
    q=P[(x>a)&(x<b)&(y>-80)&(y<-72)&(z>71.9)]; print(n,len(q),'x',np.round(np.percentile(q[:,0],[1,50,99]),2),'y',np.round(np.percentile(q[:,1],[1,50,99]),2),'z',np.round(np.percentile(q[:,2],[5,50,99]),2))
q=P[(x>-89)&(x<-84)&(y>-81.5)&(y<-76)&(z>71)]; prof('between towers y-z',(x>-88.5)&(x<-84.5),1,-82.5,-75.5,69,73,.25,.2)
prof('ridge y-z',(x>-104)&(x<-98),1,-84,-76,69,72.6,.25,.2)
prof('ridge x-z W',(y>-80.6)&(y<-79.6),0,-118,-106,67.4,72.4,.5,.2)
prof('dormer S y-z',np.abs(x+77.2)<.5,1,-89,-83,67.4,71,.25,.2); prof('dormer S x-z front',(y>-87.4)&(y<-86.6),0,-79.4,-75,67.8,71,.2,.2)
