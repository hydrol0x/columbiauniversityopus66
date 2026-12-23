import sys;sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/riverside/scripts')
from ov import *
import collections,re
T=json.load(open('riverside/raw/trees.geojson'))['features'];F=json.load(open('/home/user/columbiauniversityopus66/assets/world/features.json'))
have={(round(t[0],1),round(t[1],1)) for t in F['trees']}
c=collections.Counter();sp=collections.Counter();O=[]
for f in T:
    p=f['properties'];g=f.get('geometry') or p['location'];x,y=ll2loc(*g['coordinates'][:2])
    if not(-660<x<-300 and -700<y<700): continue
    st=(p.get('tpstructure'),p.get('tpcondition'));c[st]+=1
    O.append((x,y,float(p.get('dbh') or 0),p.get('genusspecies') or '',st))
print(len(O));print(c.most_common(20))
G=[o for o in O if 'Stump' not in (o[4][0] or '') and 'Retired' not in (o[4][0] or '') and 'Dead' not in (o[4][1] or '')]
for a,b,n in((-660,-520,'river'),(-520,-480,'embank'),(-480,-440,'lower'),(-440,-385,'slope'),(-385,-365,'upperpath'),(-365,-335,'promenade'),(-335,-300,'drive')):
    s=[o for o in G if a<o[0]<b];sp=collections.Counter(o[3].split(' - ')[-1] for o in s);print(n,len(s),'median dbh',np.median([o[2] for o in s]),sp.most_common(12))
print('in features.json already',sum((round(o[0],1),round(o[1],1)) in have or any((round(o[0]+d,1),round(o[1]+e,1)) in have for d in(-.1,0,.1) for e in(-.1,0,.1)) for o in G),len(G))
for k,(a,b) in enumerate([(-700,-350),(-350,0),(0,350),(350,700)]):
    v=V(-660,a,-290,b,3.2,50)
    for o in G:
        if a<o[1]<b: v.pt(o[0],o[1],(0,255,255) if o[2]>=12 else (0,255,0),max(2,int(o[2]/6)),1)
    v.save(f'riverside/tmp/t{k}.jpg')
