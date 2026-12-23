from fit import *
a='feb21:890'; b='tour:860'
Z=lambda x,y:(1900+x/.8,y/.8); T=lambda x,y:(1950+x,700+y)
for z in (46.1,46.2,46.3):
    print(z,'SW',np.round(on(a,Z(188,1545),2,z),2),'SE',np.round(on(a,Z(655,1640),2,z),2),'NE',np.round(on(a,Z(690,1590),2,z),2),' tour NW',np.round(on(b,T(403,1087),2,z),2),'N left',np.round(on(b,T(232,1092),2,z),2),'fold leaf',np.round(on(b,T(328,1085),2,z),2))
# iron post bottom centre, block top; post cap centre
print('post axis at block top', meet((a,Z(410,1075)),(b,T(310,900))))
print('post shoulder (z of ledge)', meet((a,Z(408,205)),(b,T(315,545))))
