from cam import *
c0=[-123.15,-9.05,42.24,-4.26,18.12,55.5,1.12]
def X0(u,v,x=-99.7): p=onx(u/3,v/3,c0,x); return [float(t) for t in p]
P=[]
for (a,b),(u,v) in {(350,622):(1221,447),(504,630):(1362,425),(430,625):(1300,432),(415,712):(1300,512),(578,628):(1435,420),(278,622):(1190,455)}.items(): P.append((*X0(a,b),u/3,v/3))
for p in P: print(np.round(p,2))
ED=[(-100.2,17.81,836/3,250/3),(-117.36,17.81,335/3,350/3),(-99.7,7.2,1099/3,250/3),(-99.7,-6.5,1590/3,250/3)]
for x0,y0 in ((-122,-10),(-121,-14),(-124,-6)):
    c=solve2(ED,P,[x0,y0,42.4,25,8,55.5,0],{6:(0,.3),2:(42.4,3.)})
def X(u,v,x=-118.3): p=onx(u/3,v/3,c,x); return round(float(p[1]),2),round(float(p[2]),2)
def Y(u,v,y): p=ony(u/3,v/3,c,y); return round(float(p[0]),2),round(float(p[2]),2)
if __name__=='__main__':
    for n,u,v in [('pier S edge R',712,600),('pier S L edge',682,600),('pier cap top',765,350),('pier bottom R',712,815),('pier bottom L',645,800),('urn top',705,215),('N pier',420,600),('N pier R',470,600),('N pier cap',505,440),('N pier bot',420,745),('gatepost L',497,760),('gatepost L r',520,760),('gatepost R',595,775),('gate mid',565,600),('lamp',562,395),('gate top',560,480),('plinth R top',610,722),('plinth R L edge',592,790),('fence bot',760,735),('fence tip',800,400),('fence rail',800,450),('base bot',1000,905),('base top',1000,755),('Nfence L end',290,545),('Nfence rail',290,560),('Nfbase',300,690)]: print(n,X(u,v))
    print('S cheek y=-1'); 
    for n,u,v in [('low end',790,690),('low top',850,650),('t1',950,600),('t2',1040,580),('land',1100,575),('t3',1200,535),('top',1310,505),('lawn a',900,680),('lawn b',1100,605),('lawn c',1250,540)]: print(n,Y(u,v,-1.0))
    print('N cheek y=2.4')
    for n,u,v in [('low end',765,630),('t1',915,588),('low bot',765,680),('t2 start',950,570),('t2 end',1090,530)]: print(n,Y(u,v,2.4))
    print('steps y=0.7')
    for n,u,v in [('s0',780,705),('s1',800,690),('s2',840,670),('bottom most',775,720)]: print(n,Y(u,v,0))
