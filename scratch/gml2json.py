# stream CityGML into compact per-building json: {bin,name,surf:[[type,[x,y,z,...]],...]} limited to a box
import re,json
X0,Y0,X1,Y1=988000,226500,1000500,241500
out=[];cur=None
t=None
with open('raw/da13.gml') as f:
    want=None
    for l in f:
        if l.startswith('<bldg:Building '): cur=dict(bin=None,surf=[]);keep=True
        elif cur is None: continue
        elif l.startswith('<gml:name>') and 'name' not in cur: cur['name']=l[10:-12]
        elif l.startswith('<gen:stringAttribute name="BIN"') and cur['bin'] is None: want=1
        elif want and l.startswith('<gen:value>'): cur['bin']=l[11:l.index('</')];want=None
        elif l.startswith('<bldg:RoofSurface'): t='R'
        elif l.startswith('<bldg:WallSurface'): t='W'
        elif l.startswith('<bldg:GroundSurface'): t='G'
        elif l.startswith('<gml:interior'): hole=True
        elif l.startswith('<gml:exterior'): hole=False
        elif l.startswith('<gml:posList'):
            v=[float(a) for a in l[l.index('>')+1:l.index('</')].split()]
            if not cur['surf'] and not (X0<v[0]<X1 and Y0<v[1]<Y1): cur=None;continue
            cur['surf'].append([t.lower() if hole else t,[round(a,3) for a in v]])
        elif l.startswith('</bldg:Building>'): out.append(cur);cur=None
json.dump(out,open('raw/b3d.json','w'));print(len(out),sum(len(b['surf']) for b in out))
