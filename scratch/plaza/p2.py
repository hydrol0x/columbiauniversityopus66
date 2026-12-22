from prof import *
bays=np.zeros(len(P),bool)
for o in (-27.35,-23.05,-18.75,-14.45,14.45,18.75,23.05,27.35): bays|=np.abs(x-(-86.42+o))<1.5
W=((x>-117)&(x<-99.5))|((x>-73.3)&(x<-56))
prof('S wing at windows',bays,1,-90.4,-88.2,45.4,48.6)
prof('S wing between',W&~bays,1,-90.4,-88.2,45.4,48.6)
prof('S centre',(x>-98.5)&(x<-74.3),1,-90.6,-88.0,45.4,48.6)
prof('E',(y>-88)&(y<-72.5),0,-55.6,-53.8,45.8,48.6)
