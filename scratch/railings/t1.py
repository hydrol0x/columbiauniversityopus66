from geo import *
import json
J=json.load(open(R+'/assets/world/features.json'))['chains']; z=41.1
seg=[]
for c in J[:4]: seg.append([(x,y,z) for x,y in c])
for q,u,w in (('tour:120',1920,1500),('tour:100',2200,1500)): 
    over(f'o_{q[5:]}.jpg',q,seg,u,w,3840,1300,.5)
