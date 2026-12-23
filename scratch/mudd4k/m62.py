import cv2,numpy as np
P='/tmp/claude-0/s/948675706019/scratchpad/mudd4k/p1/'
i=cv2.imread(P+'c62.jpg').astype(float)
def m(u,v,w,h,n):
    f=i[v:v+h,u:u+w].mean((0,1))[::-1]; o=i[v:v+h,1300+u:1300+u+w].mean((0,1))[::-1]; print(n,f.round(),o.round(),(f/o).round(2))
m(330,170,100,90,'tower'); m(800,330,150,40,'screen'); m(600,470,40,10,'brick'); m(720,600,30,14,'brick low'); m(700,384,200,6,'attic slab')
c=cv2.imread(P+'c640.jpg').astype(float)
def k(u,v,w,h,U,V,n):
    f=c[v:v+h,u:u+w].mean((0,1))[::-1]; o=c[V:V+h,U:U+w].mean((0,1))[::-1]; print(n,f.round(),o.round(),(f/o).round(2))
k(100,1000,300,400,100,3000,'west base'); k(1200,300,150,100,1500,2480,'west brick'); k(700,900,100,200,1250,3000,'room')
