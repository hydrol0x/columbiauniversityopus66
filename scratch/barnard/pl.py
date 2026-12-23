import json,numpy as np,sys
from ba import *
C={'2282':[-138.82,2.49,42.78,180.85,6.03,-.36],'2299':[-156.67,.83,42.28,182.83,19.10,-.03],'2316':[-157.58,12.86,42.41,210.29,25.41,1.47]}
try: C.update(json.load(open('/tmp/claude-0/s/948675706019/scratchpad/barnard/cams.json')))
except Exception: pass
def at(f,u,v,X=None,Y=None,Z=None):
    c=np.array(C[f],float); d=ray(c,[(u/4,v/4)])[0]; t=(X-c[0])/d[0] if X is not None else (Y-c[1])/d[1] if Y is not None else (Z-c[2])/d[2]; return np.round(c[:3]+t*d,2)
if __name__=='__main__':
    W_=-186.2
    for n,u,v in [('L1 1st head',696,672),('L1 1st sill',696,722),('L1 w',681,690),('L1 w2',712,690),('keystone gf',686,752),('tymp top',686,768),('tymp bot',686,800),('tymp l',660,800),('tymp r',716,800),('gf win bottom',686,900),('pil in',645,740),('arch corner',607,735),('pair l',1080,600),('pair r',1163,600),('pair bot',1123,622),('pedi top',1121,640),('pedi l',1075,662),('pedi r',1158,662),('win l',1101,690),('win r',1131,690),('surr l',1088,700),('surr r',1148,700),('arch l',1092,820),('arch r',1150,820),('archo l',1080,830),('arch base',1121,909),('R gf win top',1640,811)]:
        print(n,at('2282',u,v,X=W_)-[0,.95,0])
    print('2299')
    for n,u,v in [('arch l',1071,1075),('arch r',1183,1075),('archiv top',1127,985),('orn',1128,970),('archiv l',1057,1075),('archiv r',1198,1075),('door l',1300,1200),('door r',1408,1200),('door bot',1354,1246),('bar',1354,1124),('arch bot',1127,1243),('sill c',1127,946),('surr l',1085,900),('surr r',1175,900),('col2 l',1201,950),('col2 r',1268,950)]:
        print(n,at('2299',u,v,X=W_)-[0,.95,0])
