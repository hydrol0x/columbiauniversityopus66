import sys; sys.path.insert(0,'.')
from ba3 import *
X=lambda u:-117.73+u
zb=45.83; xc=-78.68; yi=-137.05
J=[(lambda U,k=k,h=h:zb-k*U['P']-h*U['t']) for k in range(6) for h in (0,1)]   # J[2k]=zb-kP, J[2k+1]=zb-kP-t
yo=lambda U:U['yo']; xcf=lambda U:U['xc']
pts=[]
for i,o in enumerate([(540,-3),(541,25.5),(542,45.5),(544,75.5),(546,95.5),(548,127),(549,148.5),(551,180),(553,202),(557,235)]): pts.append((1904,'o%d'%i,o,[xcf,yo,J[i]]))
for i,o in enumerate([(601,23.5),(604,49),(605,66),(608,93),(609,111.5),(613,138.5),(615,157.5),(617.5,185),(618,205),(620,234)]): pts.append((1904,'i%d'%i,o,[xcf,yi,J[i]]))
# doors, x only at the front arris of the opening's east jamb and frame
for n,uv,x in (('d3',(450,64),36.75),('d2',(349.5,122),32.35),('d1',(304,143),27.95)): pts.append((1904,n,uv,[X(x),yo,lambda U:U['zd']]))
# 1900
for i,o in enumerate([(492,99),(494,114.5),(495,125),(497,142),(498,152),(500,172),(500,181.5),(502,199.5),(503,210),(504,229.5),(505,239)]): pts.append((1900,'i%d'%i,o,[xcf,yi,J[i]]))
for i,o in enumerate([(443,95),(444,110),(445,121),(445,139),(446,150),(447,168),(447.5,180),(448,198),(449,208.5),(450,227)]): pts.append((1900,'o%d'%i,o,[xcf,yo,J[i]]))
wx={-76.3:'E',-72.:'D',-67.7:'C',-63.4:'B',-59.1:'A'}; hw=lambda U:U['hw']
def W(s,n,x,ua,va,ub,vb,ga,gb):   # west and east arris of an opening at the wall face, head v's and joint under sill v's
    for sg,u,v,g in ((-1,ua,va,ga),(1,ub,vb,gb)):
        if u: pts.append((s,n+'h%d'%sg,(u,v),[lambda U,sg=sg:x+sg*U['hw'],yi,lambda U:U['zh']]))
        if g: pts.append((s,n+'s%d'%sg,g,[lambda U,sg=sg:x+sg*U['hw'],yi,J[8]]))
W(1900,'E',-76.3,544,86,599,63,(554,207),(613,202))
W(1886,'B',-63.4,449,98.5,478,82,(452,191),(481,189))
W(1886,'C',-67.7,392.5,129,405,122,(394,194.5),(406,193.5))
W(1886,'D',-72.,360,147,368,142.5,None,None)
W(1896,'D',-72.,370,132,398.5,117.5,(372,226),(404,221.5))
W(1896,'E',-76.3,316,161,329,155,(317,228.5),(330,227))
W(1896,'C',-67.7,495,61,583,None,(511,215),None) if 0 else None
pts.append((1896,'Cw',(503,167),[lambda U:-67.7-U['hw'],yi,J[6]])); pts.append((1896,'Cw2',(498,122),[lambda U:-67.7-U['hw'],yi,J[4]])); pts.append((1896,'Cw3',(509,214),[lambda U:-67.7-U['hw'],yi,J[8]]))
for i,o in enumerate([(300,160.5),(300,170),(300.5,176.5),(301,187.5),(301,194),(301.5,204.5),(302,211.5),(302,221.5),(302,229),(303,240),(303,248)]): pts.append((1896,'i%d'%i,o,[xcf,yi,J[i]]))
for i,o in enumerate([(265,157),(265,167.5),(265,174),(265.5,185),(265.5,192.5),(265.5,203),(266,210.5),(266,221),(266,229),(266,239.5)]): pts.append((1896,'o%d'%i,o,[xcf,yo,J[i]]))
for i,o in enumerate([(333.5,151.5)]): pts.append((1886,'i%d'%i,o,[xcf,yi,J[i]]))
pts.append((1886,'i8',(334,199),[xcf,yi,J[8]])); pts.append((1886,'joint',(440,154.5),[lambda U:-64.6,yi,J[5]])) if 0 else None
cams={1904:[-75.1,-144,42.2,154.8,6.2,-.2],1900:[-68,-143,42.2,165,2,0],1896:[-62,-141.5,42.2,160,2,0],1886:[-54,-142,42.2,172,1,0]}
un=dict(P=(.85,.1),t=(.52,.1),yo=(-139.1,.4),xc=(-78.68,.3),zd=(45.2,.4),hw=(.69,.05),zh=(45.25,.1))
if __name__=='__main__':
    C,U=bundle(cams,pts,un,show=1.6)
    from addpose import add
    for s,c in C.items(): add(s,c)
