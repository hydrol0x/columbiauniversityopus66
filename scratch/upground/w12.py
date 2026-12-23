from w4 import *
k=lambda x,y:(1920-800+(x-960)*1600/960,1500-450+y*1600/960)
for n,p,z in [('bench N',(985,472),46.25),('bench N L',(960,470),46.25),('bench S L',(1118,430),46.25),('bench S R',(1180,415),46.25),('door foot',(1040,445),45.8),('lamp by stair',(1255,480),45.7),('stair top L',(1090,490),45.7),('stair top R',(1200,480),45.7),('terrace corner',(1190,385),45.8)]: print(n,hit('drone2','202',*k(*p),z))
