from ac2 import *
print('-----')
for t in (816,818,820,822,824,826): 
    try: o,d=dray('tour',str(t),1920,1080); print(t,np.round(o[:3],2),np.round(d/np.linalg.norm(d),2))
    except Exception as e: print(t,'none')
def F(t,x,y,col,row): return ray(t,FULL,x-908.5*col,y-511*row)
def at(name,r,z): q=onz(r,z); print(name,q); return q
# 828 cell col1,row1 : block NW corner
q=at('828 NE-block W corner bottom',F(828,1255,905,1,1),46.4); print(' top',up(F(828,1255,842,1,1),q))
q=at('828 NW-block N corner(E) bottom',F(828,1480,860,1,1),46.35); print(' top',up(F(828,1480,826,1,1),q))
for n,x,y,z in [('NW low bed corner',1560,868,46.1),('bench',1605,878,46.1),('steps foot corner NE',1350,1021,46.1),('step1 far',1575,878,46.1),('step top far',1255,858,46.85)]: at('828 '+n,F(828,x,y,1,1),z)
q=at('826 NW block NE corner',F(826,310,858,0,1),46.4); print(' top',up(F(826,310,820,0,1),q)); q=at('826 NW block N/W corner',F(826,366,848,0,1),46.2); print(' top',up(F(826,366,818,0,1),q))
q=at('826 low bed NE',F(826,372,858,0,1),46.2); print(' top',up(F(826,372,838,0,1),q)); q=at('826 low bed NW',F(826,460,853,0,1),46.1); print(' top',up(F(826,460,838,0,1),q))
at('826 step foot W end',F(826,440,866,0,1),46.1); at('826 step1 left',F(826,0,1010,0,1),46.1)
q=at('820 NE block NW corner',F(820,470,456,0,0),46.4); print(' top',up(F(820,470,407,0,0),q)); q=at('820 NE block NE?',F(820,388,456,0,0),46.25); print(' top',up(F(820,388,407,0,0),q))
q=at('820 NW block NE',F(820,755,440,0,0),46.4); print(' top',up(F(820,755,402,0,0),q))
for n,x,y in [('bench L',165,498),('bench R',330,492),('foot of steps E',380,494),('foot of steps mid',600,492)]: at('820 '+n,F(820,x,y,0,0),46.1)
