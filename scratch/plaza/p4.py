from prof import *
C=(x>-97.8)&(x<-75.3); X=(x>-117)&(x<-56)
prof('S centre entab',C,1,-91.0,-87.4,57.6,60.4); prof('N centre entab',C,1,-73.0,-69.0,57.6,60.4)
import sys
def h(n,ax,s,a,b,st=.05):
    v=P[s&(P[:,ax]>a)&(P[:,ax]<b)][:,ax]; c,e=np.histogram(v,np.arange(a,b+st/2,st)); print(n,len(v),' '.join(f'{e[i]:.2f}:{c[i]}' for i in range(len(c)) if c[i]>max(0,len(v)*.02)))
h('S centre x of ledge',0,(z>59.5)&(z<59.9)&(y>-90.6)&(y<-89.35),-102,-71,.2)
h('N centre x of ledge',0,(z>59.5)&(z<59.9)&(y<-69.3)&(y>-70.75),-102,-71,.2)
h('S centre wall main',1,C&(z>49)&(z<57.5),-91,-86.5); h('S centre 3f',1,C&(z>60.1)&(z<63.2),-90,-87)
h('N centre wall main',1,C&(z>49)&(z<57.5),-73.5,-69); h('N centre 3f',1,C&(z>60.1)&(z<63.2),-73.5,-70)
prof('eave E',(y>-87)&(y<-73),0,-57,-53.6,66.8,69.2); prof('eave N',X,1,-73.2,-69.4,66.8,69.2)
