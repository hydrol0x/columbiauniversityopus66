import cv2,numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/sgrounds/'
L=lambda i,x,y,r=6: np.mean(((i[y-r:y+r,x-r:x+r].reshape(-1,3).astype(float)/255)**2.2),0)[::-1]
def t(d,s,k,b,k2,b2,r=6):
    i=cv2.imread(f'{S}{d}/tour_{s:04d}.jpg'); f,o=i[:1080],i[1080:]; A,B,C,D=L(f,*k,r),L(f,*b,r),L(o,*k2,r),L(o,*b2,r); q=(A/B)/(C/D); print(s,'film',np.round(A/B,2),'ours',np.round(C/D,2),'-> albedo factor',np.round(q,2),'tint factor',np.round(q**(1/2.2),2))
if __name__=='__main__':
    t('p1',1696,(250,980),(700,980),(200,1000),(700,1000)); t('p1',1696,(400,890),(650,900),(400,900),(650,900))
    t('p1',1850,(1700,965),(1200,1000),(1700,980),(1200,1000)); t('p1',1850,(1500,920),(1150,950),(1500,950),(1150,950))
    t('p1',1316,(1300,1010),(1040,1030),(1300,970),(1040,970)); t('p1',1304,(400,1035),(200,1000),(600,990),(300,960))
