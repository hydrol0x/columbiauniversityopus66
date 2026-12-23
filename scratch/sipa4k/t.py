from g270 import *
print('bed1 near corner',A(1073,367),'right far',A(1278,262),'height',h((1073,367),(1080,292)))
print('bed1 left wall seen at bins',A(935,340))
print('bed2 near corner',A(1395,190),'right',A(1566,112),'left',A(1290,170))
print('bed3',A(1660,60),A(1555,45))
print('bins',A(718,333),A(805,355),A(893,370),'bin h',h((718,333),(718,212)))
print('table1',A(737,148),'table right',A(1690,295))
print('posts',[A(x,y) for x,y in ((167,163),(247,136),(328,110),(404,85),(476,61),(546,38))],'h',h((167,163),(167,68)))
print('setts N edge',A(0,378),A(560,490),A(1140,612),A(1720,745))
