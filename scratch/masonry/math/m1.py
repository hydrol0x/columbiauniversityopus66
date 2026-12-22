import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/masonry/earl')
import wall; from wall import *
wall.XC=wall.YC=0
P=load('drone2'); k=202 if 202 in P else '202'
s=2.3
def r1(x,y): return (0+x/s,730+y/s)
def r2(x,y): return (420+x/s,730+y/s)
W=lambda uv,x=-117.95: hit(P,k,uv,(x,0,0),(1,0,0))
# window heads and sills in attic on the wall plane
R=lambda x,y: (0+x*840/908., 585+y*630/1022.)     # first raw crop 840: x0 = 0, y0 = 900-315
for n,(x,y) in dict(win1L=(44,730),win1R=(165,715),sill1=(110,985),win2L=(478,678),win2R=(580,662),sill2=(530,915),frame2L=(440,660),frame2R=(632,630),slabL=(745,625),slabR=(822,600),slabtop=(780,620),slabbot=(780,865),belt=(800,905)).items(): print(n,hit(P,k,R(x,y),(-117.36,0,0),(1,0,0)))

R2=lambda x,y: (0+(x-908)*840/908., 1385+y*630/1022.)      # raw 420 1700 840
for n,(x,y) in dict(w3L_glass=(985,55),w3R=(1120,20),w3_sill=(1060,372),sillbot=(1060,455),sillL=(948,430),sillR=(1205,380),frameL=(945,100),frameR=(1190,100),win4glassL=(1015,690),win4R=(1160,655),win4frL=(965,660),win4frR=(1220,575),key_top=(1095,570),key_bot=(1095,665),keyL=(1060,620),keyR=(1128,600),wR_L=(1435,540),wR_R=(1565,500),wR_sill=(1510,920),wR_frL=(1395,520),wR_frR=(1610,440),pierL=(1690,300),pierR=(1775,300)).items(): print(n,hit(P,k,R2(x,y),(-117.36,0,0),(1,0,0)))
