from facetri import loc,tri,ray,np,C
A,B,D,E,F=12857,12917,13336,13396,13216
ob={'plinth low NE':[(D,315.5,278),(E,290,268),(F,436.2,272)],'plinth low NW':[(D,582.5,277.5),(E,542,268),(F,616.2,260)],'plinth low SE':[(A,309,220.4),(B,240.6,260.6),(F,388.7,263)],
'die top NE':[(D,311.2,300.5),(E,284.5,288),(F,428.7,297.5)],'die top NW':[(D,588.7,302),(E,548,293)],'die top SE':[(A,307.4,235.6),(B,240,291)],
'plq TL':[(D,425.7,312),(E,390.7,299.5),(F,529.2,297)],'plq TR':[(D,473.7,312),(E,435.5,300),(F,560.7,293.7)],'plq BL':[(D,425.7,342),(E,390.7,327.5),(F,530.5,326.2)],'plq BR':[(D,473,342.5),(E,435.5,327),(F,560,321)]}
for k,o in ob.items(): x,e=tri(o); print(k,loc(x).round(3),e)
# base: intersect single rays with planes
def pl(q,ax,v): c,r=ray(*q); a,b=loc(c),loc(c+r); d=b-a; return a+d*(v-a[ax])/d[ax]
print('base SE on x?', [pl((A,301.4,305.4),2,z).round(3) for z in (-.1,0,.1)],'W',[pl((A,222,271),2,z).round(3) for z in (-.1,0,.1)],'NE',[pl((A,350.6,289.4),2,z).round(3) for z in (-.1,0,.1)])
