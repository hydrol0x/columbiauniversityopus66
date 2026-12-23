import sys; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path[:0]=[S,S+'/pz4k_tools']
import film,cv2,numpy as np,pzfix
from ortho import ortho
L=lambda x:((x/255+.055)/1.055)**2.4
def m(view,d,face,C,b,s):
    f,sec=film.view(view); c=film.cam(f,sec); u=film.film(f,sec); r=cv2.imread(f'../pz4k_r/{d}/{f}_{sec}.jpg'); o=[]
    for i in (u,r):
        t=[np.mean(L(ortho(i,c,face,C,*q,20).reshape(-1,3).astype(float)),0)[::-1] for q in (b,s)]; o.append(t[0]/t[1])
    print(view,face,'brick/stone film',np.round(o[0],3),'ours',np.round(o[1],3),'film/ours',np.round(o[0]/o[1],2))
if __name__=='__main__':
    m('drone1:146','o1','E',-99.07,(-155,-148,64.0,64.3),(-155,-148,66.42,66.6)); m('drone1:146','o1','E',-99.07,(-154.1,-151.5,57,64.0),(-155,-148,66.42,66.6))
    m('drone1:12','o1','N',-174.87,(-102.6,-100.2,62,64.2),(-99.6,-99.2,62,64.2))
    m('tour:1888','n1','E',-99.07,(-154.1,-151.5,62,64.3),(-155,-148,66.75,66.9)); m('tour:1880','o1','E',-99.07,(-154.1,-151.5,62,64.3),(-155,-148,66.55,66.7))
    m('tour:1934','o1','E',-105.71,(-164.6,-163.6,52,54.3),(-156.4,-156.2,54,60)) 
