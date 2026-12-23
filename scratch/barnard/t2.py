from tri import *
def q(f,l,X,yy=.55):
    for n,u,v in l:
        p=at(f,u,v,X=X); print(f,'%-16s y %.2f z %.2f'%(n,(p[1]-yy)*1.04,43.2+(p[2]-43.2)*1.015))
q('2282',[('arch bottom',1250,526),('archi/frieze',1250,509),('frieze top',1250,487),('corn low',1250,478),('corn top',1250,452),('left tip',1009,452),('left wall frieze edge',1031,500),('cap bottom',1187,565),('cap l',1165,532),('cap r',1213,532)],-183.75)
q('2282',[('col l',1168,640),('col r',1203,640)],-184.35)
q('2299',[('col1 r?',1040,950),('stylobate',1370,1252),('door step top',1370,1250),('steps bot',1370,1300)],-184.35)
print('steps bottom on z=41.8',at('2299',1370,1300,Z=41.8), 'top at 42.7',at('2299',1370,1252,Z=42.7))
# gate, plane -164.45
G=-164.45
def g(f,l,X=G,yy=.43):
    for n,u,v in l:
        p=at(f,u,v,X=X); print(f,'%-18s y %.2f z %.2f'%(n,p[1]-yy,p[2]))
g('2299',[('beam top L',900,672),('beam bot',900,692),('letter band bot',900,725),('rail2 bot',900,742),('beam c top',1330,662),('beam c bot',1330,682),('rail c top',1330,722),('rail c bot',1330,738),
 ('outer iron post l',583,900),('outer post r',650,900),('inner post l',878,900),('inner post r',960,900),('inner post2 l',1712,900),('inner post2 r',1795,900),('outer2 l',2040,800),('outer2 r',2130,800),('leaf meet',1333,1100),('leaf R edge',1410,1100),
 ('medal L c',791,598),('medal L r',820,598),('medal N c',1893,573),('medal L top',800,525),('shield tl',1282,485),('shield tr',1372,485),('shield bot',1328,575),('crest top',1326,340),('side crest1',1168,455),('scroll left end',1000,665),('leaf left spike',1010,1240),('top spikes',700,775),('top spikes base',700,800),('S pier shaft r',560,800),('S pier shaft l',345,800),('S shaft r low',500,1300),('S pier l low',215,1300)])
g('2299',[('booth eave l',1808,1030),('booth eave r',2425,980),('booth roof ridge l',2020,885),('booth roof ridge r',2130,885)],X=-162.2)
