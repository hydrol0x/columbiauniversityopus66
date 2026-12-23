import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
import cv2
C=S+'colour/c2/'; p=dict(F.CAM)
def un(c,day): s=1.08-.52*day; c=c.copy(); c[1]=(c[1]+.2*c[0])/(1+.2*s); return c
def med(i,b,k,q=None): x0,y0,x1,y1=[int(v*k) for v in b]; a=i[y0:y1,x0:x1].reshape(-1,3).astype(float); a=a if q is None else a[(a.sum(1)>=np.percentile(a.sum(1),q[0]))&(a.sum(1)<=np.percentile(a.sum(1),q[1]))]; return np.median(a,0)[None]
def run(f,day,k,rows,ref):
    i=cv2.imread(C+f+'.jpg'); R={}
    for n,a,b in rows: R[n]=(un(invert(med(i,a,k),p)[0],day),un(invert(med(i,b,k),p)[0],day),med(i,a,k)[0,::-1],med(i,b,k)[0,::-1])
    for n in R: a=R[n][0]/R[ref][0]; b=R[n][1]/R[ref][1]; print('%-6s %-12s film %s ours %s  raw film/ours %.2f %.2f %.2f   against %s %.2f %.2f %.2f'%(f,n,R[n][2].astype(int),R[n][3].astype(int),*(R[n][0]/R[n][1]),ref,*(a/b)))
run('p534',0,3600/1600,[('panel',(400,100,600,170),(1000,100,1250,180)),('panel2',(200,120,330,160),(860,110,960,140)),('brick',(100,170,300,220),(860,170,1000,230)),('step',(500,78,700,85),(1100,85,1300,95))],'brick')
# stacked ones: film above, ours below
run('p706',0,1.5,[('panel',(760,580,1000,620),(760,560+390,1100,985)),('panel2',(860,500,960,530),(840,885,1040,905)),('brick',(600,560,680,620),(1000+130,930,1200,990)),('wall',(560,405,850,440),(560,800,850,835))],'brick') if False else None
i=cv2.imread(C+'p706.jpg'); print(i.shape)
run('p706',0,1.5,[('panel',(760,270,1000,310),(760,640,1100,680)),('panel2',(860,190,960,220),(840,575,1040,595)),('brick',(600,250,680,310),(1130,620,1200,680)),('wall',(560,95,850,125),(560,490,850,520))],'brick')
run('p646',0,1.5,[('panel',(420,330*0+300,800,560) if False else (450,250,900,420),(1000,900,1200,1000) if False else (420,900,560,1000)),],'panel')
