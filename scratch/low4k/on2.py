import sys; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); sys.argv=['film.py']
import film as F, numpy as np
v=F.v; F.size(3840,2160); f,s=F.view('drone2:552'); c=F.cam(f,s); print('cam',np.round(c,2))
def on(axis,val,U,V):
    o=np.array(c[:3]); B=v.basis(c[3],c[4],c[6]); fo=v.focal(c[5]); r=np.array([(U-1920)/fo,(V-1080)/fo,1])@B; t=(val-o[axis])/r[axis]; return o+t*r
def pj(*P): return np.round(v.project(np.array(P,float),list(c))[0],1).tolist()
print('check corners', pj((-14.48,-31.32,68.23),(14.48,-31.32,68.23),(0,-17.25,74.2),(-6.52,-17.25,67.68),(6.52,-17.25,67.68),(29.35,-16.75,68.1),(0,0,87.7)))
k=1.017
def q6(x,y): return 3280+x*k/3, 930+y*k/3
def q7(x,y): return 2070+x*k/3, 960+(y*k-910)/3
def q8(x,y): return 2550+x*k/3, 1040+(y*k-1700)/3
for n,(U,V),z in [('chimE base L',q6(78,615),67.6),('chimE base R',q6(215,625),67.6),('leadE foot R',q6(785,630),67.7),('leadE foot L',q6(295,500),67.7),('leadE top L',q6(285,435),70),('leadE top R',q6(730,430),70),('cop1 L',q6(430,430),70),('cop1 apex',q6(550,340),72),('cop2 L',q6(360,340),70),('cop2 apex',q6(490,255),72),('cop3 L',q6(605,270),69),('cop3 R',q6(800,270),69),('patch a',q6(700,390),68),('patch b',q6(810,370),68),('patch c',q6(945,490),68),('patch d',q6(765,515),68),
  ('leadW foot L',q7(400,1330),67.7),('leadW top L',q7(480,1195),70),('leadW top R',q7(800,1195),70),('chimW base L',q7(795,1360),67.6),('chimW base R',q7(900,1370),67.6),('blk a',q7(500,1510),68),('blk b',q7(700,1360),68),('blk c',q7(1120,1375),68),('box L',q7(405,1140),68),('box R',q7(570,1130),68),
  ('mid blk a',q8(570,1935),68),('mid blk b',q8(515,2065),68),('mid blk c',q8(1580,1970),68),('mid blk d',q8(1580,2095),68),('sky1 L',q8(715,2050),68),('sky1 R',q8(875,2045),68),('sky2 L',q8(760,1915),68),('sky2 R',q8(920,1915),68),('vent1',q8(435,1955),68),('vent2',q8(1030,1970),68),('pole',q8(468,2070),68),('duct',q8(690,2055),68)]: print(n,np.round((U,V),0),np.round(on(2,z,U,V),2))
