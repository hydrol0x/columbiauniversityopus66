import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/st'); from tri import *
D='tour240'
def show(k,o):
    X,e=tri(o); print('%-16s'%k,np.round(X,3),[(int(a),int(b)) for a,b in e],'-> 234',np.round(pr(X,A)).astype(int),'266',np.round(pr(X,B)).astype(int))
show('book cover R',{C:(2190,640),E:(1950,610)}); show('book cover L',{C:(1707,640),E:(1613,590)}); show('gutter front',{C:(1950,612),E:(1783,592)}); show('page top L',{C:(1770,592),E:(1650,560)}); show('page top R',{C:(2110,592),E:(1905,570)})
show('knee L top',{C:(1905,635),E:(1735,605)}); show('knee R top',{C:(2030,632),E:(1830,605)}); show('slabL',{C:(1580,590),E:(1498,508)}); show('hand L tip',{C:(2460,232),E:(2183,270)}); show('neck pit',{C:(1945,490),E:(1775,440)}); show('gown pin',{C:(1945,500),E:(1780,455)})
show('toe R',{C:(2040,1180),E:(1830,985)}); show('drape fold L',{C:(1620,940),E:(1545,810)}); show('drape fold R',{C:(2215,945),E:(1945,840)})
for x in (-.4,0,.4):
    for y in (.4,.7,1.0): print(x,y,'z1.45 ->',np.round(pr((x,y,1.45),B)).astype(int),np.round(pr((x,y,1.45),A)).astype(int))
