import sys,json,math,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
from frame import ll2loc
osm=json.load(open(S+'raw/osm.json')); osm=osm['elements'] if isinstance(osm,dict) else osm
def ways(): 
    for e in osm:
        if e['type']=='way' and e.get('geometry'): yield e,np.array([ll2loc(p['lon'],p['lat']) for p in e['geometry']])
if __name__=='__main__':
    n=0
    for e,L in ways():
        t=e.get('tags',{})
        if t.get('footway')=='crossing' and abs(L[:,0]).max()<520 and -620<L[:,1].min() and L[:,1].max()<520: n+=1; print(e['id'],L[0].round(1),L[-1].round(1),len(L),t.get('crossing'),t.get('crossing:markings'))
    print(n)
    R={}
    for e,L in ways():
        t=e.get('tags',{}); h=t.get('highway')
        if h in('primary','secondary','tertiary','residential','unclassified') and abs(L[:,0]).min()<520 and L[:,1].max()>-700 and L[:,1].min()<600:
            print(t.get('name'),h,'lanes',t.get('lanes'),'oneway',t.get('oneway'),'cyc',{k:v for k,v in t.items() if 'cycle' in k or 'turn' in k or 'parking' in k or 'width' in k},L[0].round(0),L[-1].round(0),len(L))
