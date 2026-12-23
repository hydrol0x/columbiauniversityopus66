import cv2,numpy as np,sys,os
T='/tmp/claude-0/s/948675706019/scratchpad/trunks/'; lin=lambda x:((x/255.)**2.2)
def m(p,s,off,u,v,w,h):
    i=cv2.imread(T+f'{p}/tour_{s:04d}.jpg'); H=i.shape[0]//2; c=lin(i[off*H+v:off*H+v+h,u:u+w,::-1].astype(float)); return ' '.join('%.4f'%x for x in c.reshape(-1,3).mean(0)), ' '.join('%.4f'%x for x in np.percentile(c.mean(-1),[5,50,95]))
a=os.environ.get('A','a1')
R=[(1700,'dark',(440,250,80,400),(430,250,80,400)),(1700,'pale',(500,560,45,300),(510,560,50,300)),(1520,'L',(1510,300,90,500),(1590,300,80,500)),(1520,'R',(1620,300,60,500),(1720,500,60,300)),(1290,'pin oak',(680,400,50,350),(650,400,60,350)),(1438,'elm',(395,450,70,250),(270,400,120,350)),(46,'walk 33in',(590,500,130,350),(590,500,150,350)),(46,'right thin',(1300,300,60,250),(1300,300,40,250)),(292,'plane',(1560,350,130,330),(1540,400,120,300))]
for s,n,f,g in R: print(s,n,'film',m(a,s,0,*f),'| after',m(a,s,1,*g))
