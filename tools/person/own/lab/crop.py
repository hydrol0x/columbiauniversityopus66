import cv2
P='pics/'; g=cv2.imread(P+'stylegan-teaser.png'); s=256
for n,(r,c) in dict(p01=(0,0),p02=(0,1),p03=(0,3),p04=(0,4),p05=(1,0),p06=(1,1),p07=(1,3),p08=(1,4),p09=(2,0),p10=(2,1),p11=(2,3),p12=(2,4)).items(): cv2.imwrite(P+n+'.png',g[r*s:r*s+s,c*s:c*s+s])
g=cv2.imread(P+'stylegan2-teaser-1024x256.png')
for n,c in dict(p13=0,p14=1,p16=3).items(): cv2.imwrite(P+n+'.png',g[:,c*s:c*s+s])
g=cv2.imread(P+'stylegan3-teaser-1920x1006.png')
cv2.imwrite(P+'p17.png',g[31:474,1444:1888]); cv2.imwrite(P+'p18.png',g[529:972,1444:1888])
