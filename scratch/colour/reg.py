# reg.py: colours of hand-picked regions, film | ours, relative to a reference region (clean stone) in the same light
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
import cv2
def stat(i,b): x0,y0,x1,y1=b; return i[y0:y1,x0:x1].reshape(-1,3).astype(float)
def run(path,film,ours,ref,p=dict(F.CAM)):
    i=cv2.imread(path); R=[]
    for side,D in (('film',film),('ours',ours)):
        c={k:invert(np.median(stat(i,b),0)[None],p)[0] for k,b in D.items()}; R.append(c)
    print(path.split('/')[-1]); 
    for k in film:
        a,b=(R[0][k]/R[0][ref],R[1][k]/R[1][ref]); la,lb=lch(R[0][k]),lch(R[1][k]); print('  %-14s film %s ours %s | against %s: film %.2f %.2f %.2f ours %.2f %.2f %.2f -> ours x %.2f %.2f %.2f | raw film/ours %.2f %.2f %.2f'%(k,np.median(stat(i,film[k]),0)[::-1].astype(int),np.median(stat(i,ours[k]),0)[::-1].astype(int),ref,*a,*b,*(a/b),*(R[0][k]/R[1][k])))
C=S+'colour/c1/'
if __name__=='__main__':
    k=3200/1900; q=lambda *b: tuple(int(v*k) for v in b)
    run(C+'jj1504.jpg',dict(stone=q(400,205,500,300),stone_low=q(140,440,280,560),brick=q(380,30,490,110),brick2=q(700,90,800,200),brick_side=q(20,60,90,200),pane_up=q(510,70,565,115),pane_dark=q(285,268,350,325),shade=q(292,500,365,545),sash=q(355,200,366,330)),dict(stone=q(1335,215,1440,300),stone_low=q(1090,470,1220,560),brick=q(1310,30,1420,110),brick2=q(1640,120,1750,200),brick_side=q(965,60,1040,170),pane_up=q(1445,70,1500,118),pane_dark=q(1225,282,1290,325),shade=q(1245,500,1318,545),sash=q(1297,205,1308,325)),'stone')
    run(C+'jj1530.jpg',dict(stone=q(150,480,190,600),brick=q(205,270,300,300),brick2=q(730,150,780,330),brick3=q(530,60,570,110),pier=q(705,150,730,300),pane=q(228,170,262,230),pane_dn=q(505,60,524,95),cornice=q(640,430,760,460),bark=q(395,250,425,400)),dict(stone=q(1170,480,1190,540),brick=q(1090,260,1190,300),brick2=q(1660,150,1720,330),brick3=q(1480,250,1510,300),pier=q(1660,130,1680,190),pane=q(1180,215,1215,270),pane_dn=q(1525,60,1550,120),cornice=q(1550,390,1690,430),bark=q(1350,500,1400,650)),'stone')
    run(C+'pu1882.jpg',dict(rust=q(60,215,170,280),pier=q(265,250,370,340),pier2=q(265,590,360,650),side=q(440,350,640,450),side_lo=q(450,560,640,640),frieze=q(560,130,660,230)),dict(rust=q(1040,215,1150,285),pier=q(1250,250,1390,340),pier2=q(1250,570,1390,660),side=q(1400,350,1590,450),side_lo=q(1400,560,1590,640),frieze=q(1560,90,1660,190)),'rust')
    run(C+'pu1886.jpg',dict(rust=q(620,390,690,440),rust2=q(560,470,690,540),paving=q(20,850,280,940),pane=q(870,330,940,540),sash=q(855,60,868,280),reveal=q(790,320,835,560)),dict(rust=q(1560,200,1620,270),rust2=q(1570,480,1690,550),paving=q(980,860,1230,940),pane=q(1850,330,1895,480),sash=q(1790,60,1815,280),reveal=q(1735,320,1775,560)),'rust')
