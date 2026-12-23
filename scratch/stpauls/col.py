import cv2,numpy as np,sys
im=cv2.imread('c1.jpg').astype(float); s=1.5; R=['324','896','900','864','1136']; H=546
def reg(sec,side,x0,y0,x1,y1):
    k=R.index(sec); y=k*H; x=0 if side=='f' else 966; a=im[int(y+y0*s):int(y+y1*s),int(x+x0*s):int(x+x1*s)].reshape(-1,3)[:,::-1]; l=(a/255)**2.2; return l.mean(0)
def show(n,sec,box,box2=None):
    f=reg(sec,'f',*box); r=reg(sec,'r',*(box2 or box)); g=lambda v:np.round(255*v**(1/2.2)).astype(int); print(f'{n:22s} {sec} foot {g(f)} rend {g(r)} ratio f/r {np.round(f/r,2)}')
show('N wall W','864',(20,130,120,240)); show('N wall E','864',(480,130,560,200)); show('N pier','864',(140,100,200,200))
show('N base W','864',(10,252,50,262)); show('N base mid','864',(220,262,340,272))
show('N band','864',(10,68,90,72)); 
show('pier S 324','324',(385,190,420,215),(400,190,425,215)); show('lintel','324',(255,168,375,172)); show('column','324',(291,220,299,270),(292,220,300,270))
show('porch wall back','900',(270,335-0,300,350)) if 0 else None
show('col 900','900',(110,300,150,330),(110,300,150,330)); show('col 896','896',(60,100,130,250)); show('brick pier 896','896',(455,100,490,160),(455,100,490,160))
show('porch side wall 896','896',(345,110,385,170)); show('porch back 896','896',(255,190,285,230)); show('dframe 896','896',(222,150,240,250)); show('door 896','896',(160,150,200,250))
show('floor 896','896',(230,320,330,335)); show('step 896','896',(380,310,440,320)); show('apse/1136 brick','1136',(217,195,245,215)); show('sky1136','1136',(100,20,300,50))
