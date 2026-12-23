import cv2,numpy as np
def m(o,c,r): x,y,X,Y=r; p=o[y:Y,x+c*620:X+c*620].reshape(-1,3).astype(float).mean(1); return '%.0f (10%% %.0f, 90%% %.0f)'%(p.mean(),*np.percentile(p,[10,90]))
o=cv2.imread('../statues/final_alma_bronze_stone.jpg')
for n,R in dict(lap=((200,330,420,540),(200,330,420,540),(200,330,420,540)),bodice=((250,240,370,300),)*3,block=((100,850,515,905),(100,850,515,905),(100,850,515,905)),block_low=((100,955,515,1020),)*3,base=((60,1060,600,1150),)*3).items(): print(n,[m(o,c,R[c]) for c in range(3)])
