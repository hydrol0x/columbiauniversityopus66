from back import back
# projection of a corner feature: find the offset at which s = -offset
for n,g,X,Y in [('slab top','g1',1578,797),('slab foot','g1',1568,872),('die bot','g1',1532,790),('die mid','g1',1522,740),('shelf','g1',1530,677),('shelf under','g1',1526,702),('upper belt','g3',1510,672),('upper belt b','g3',1497,712),('lower belt','g3',1508,803),('lower belt b','g3',1497,848),('attic pil face','g3',1478,520),('pil cap','g3',1492,325),('corona top','g3',1562,163),('corona bot','g3',1553,232),('gutter bot','g3',1560,195),('modil','g3',1540,270),('pier base','g1',1513,650),('pil edge','g3',1487,665)]:
    a,b=-1.,2.
    f=lambda o: back(g,X,Y,o)[0]+o
    for _ in range(50):
        m=(a+b)/2
        if f(a)*f(m)<=0: b=m
        else: a=m
    print(n,'proj %.2f'%m,'z %.2f'%back(g,X,Y,m)[1])
