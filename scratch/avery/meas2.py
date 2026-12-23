from meas import q,W,E,S,N
import sys
P=float(sys.argv[1]) if len(sys.argv)>1 else -1.2
a=q(362,240,140,6,('x',W))
print('--- columns at',P)
for n,x0,x1,xb0,xb1,ym,yb,yt in [('c1',100,160,60,155,300,735,130),('c2',382,450,362,452,300,735,110),('c3',697,772,692,790,300,735,95),('c4',1010,1085,1010,1130,300,735,75)]:
    a(n+' L',x0,ym,P); a(n+' R',x1,ym,P); a(n+' bL',xb0,yb,P); a(n+' bR',xb1,yb,P); 
a('c3 base bottom (plinth top)',740,828,P-.6); a('c3 shaft bottom',740,770,P); a('c3 cap bottom',740,97,P-.3); a('c3 cap top',735,66,P-.5); a('c4 cap top',1050,52,P-.5); a('c1 cap top',135,100,P-.5)
a('cap3 L',672,85,P-.5); a('cap3 R',787,85,P-.5)
a('arch top3',735,40,P-.6); a('frieze',735,20,P-.6)
print('--- wall')
for t,x,y in [('win L',537,170),('win R',632,170),('win top',585,135),('win sill',585,318),('win S L',838,160),('win S R',940,160),('win S top',888,122),('win S sill',888,308),
 ('arch c out L',468,480),('arch c out R',692,480),('arch c out top',580,400),('arch c in L',495,540),('arch c in R',678,540),('arch c in top',585,452),('lunette sill C',585,597),('door head top',585,615),('door head bot',585,645),('side panel L',480,700),('door frame L',518,700),('door L',535,760),('door R',645,760),('door frame R',655,760),('side panel R',682,760),('threshold',585,880),
 ('arch s out L',786,500),('arch s out R',1015,500),('arch s out top',905,408),('arch s in L',820,540),('arch s in R',995,540),('arch s in top',905,452),('stone sill s',905,600),('brick panel bot s',905,830),('brick panel L',820,700),('brick panel R',1000,700),('tablet top',910,665),('tablet bot',910,795),('tablet L',880,730),('tablet R',945,730),
 ('arch n out L',185,480),('arch n out R',365,480),('arch n out top',285,420),('arch n in L',205,560),('arch n in R',360,560),('tablet n L',252,730),('tablet n R',310,730),('tablet n top',282,660),('tablet n bot',282,790),('mould ring in C (rad)',585,478),('lunette bar',585,540),('win S(-3)L',1218,200),('S3 R',1320,200),
 ('anta n R',188,300),('anta c2 R',465,300),('anta 3 L?',690,300),('anta c3 R',780,300),('strip L',1085,200),('strip R',1108,200),('strip R low',1140,650),('string at right',1200,75)]: a(t,x,y)
for t,x,y in [('step top L',400,890),('step top R',660,890),('step bot L',385,950),('step bot R',650,950)]: a(t,x,y,-2.2)
